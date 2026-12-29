# -*- coding: utf-8 -*-
# Construye en Revit el modelo descrito en las tablas de "datos". No lleva medidas de ninguna obra.
# Lo ejecuta construir.ps1. No muestra ventanas: deja todo en resultado.txt
import codecs
import sys
import traceback

D = r'@@CARPETA@@'
PLANTILLA = r'C:\ProgramData\Autodesk\RVT 2027\Templates\Default_M_ENU.rte'
P = u'OBRA_'
L = []

try:
    unicode
except NameError:
    unicode = str


def anotar(t):
    L.append(t if isinstance(t, unicode) else unicode(t))
    f = codecs.open(D + u'/resultado.txt', 'w', 'utf-8')
    f.write(u'\n'.join(L))
    f.close()


try:
    anotar(u'inicio')
    sys.path.insert(0, D)
    import cuadro as cu
    d = cu.Datos(D + u'/datos')
    errores = cu.revisar(d)
    if errores:
        raise ValueError((u'Tablas con errores: ' + u' | '.join(errores)).encode('utf-8') if str is bytes
                         else u'Tablas con errores: ' + u' | '.join(errores))
    num, val = cu.num, d.val

    import clr
    from System.Collections.Generic import List
    from Autodesk.Revit import DB
    app = __revit__.Application
    BIP, CAT = DB.BuiltInParameter, DB.BuiltInCategory
    doc = app.NewProjectDocument(PLANTILLA)

    def ft(m):
        return m / 0.3048

    def pt(x, y, z=0.0):
        return DB.XYZ(ft(x), ft(y), ft(z))

    def nom(e):
        return DB.Element.Name.__get__(e)

    def todos(clase):
        return list(DB.FilteredElementCollector(doc).OfClass(clase))

    # ---------- avisos: se borran, pero quedan contados
    AVISOS = {}

    class Revisar(DB.IFailuresPreprocessor):
        def PreprocessFailures(self, acc):
            malo = False
            for f in list(acc.GetFailureMessages()):
                t = f.GetDescriptionText()
                if f.GetSeverity() == DB.FailureSeverity.Warning:
                    AVISOS[t] = AVISOS.get(t, 0) + 1
                    acc.DeleteWarning(f)
                else:
                    anotar(u'FALLA: ' + t)
                    malo = True
            return DB.FailureProcessingResult.ProceedWithRollBack if malo else DB.FailureProcessingResult.Continue

    def transaccion(nombre, accion):
        t = DB.Transaction(doc, nombre)
        t.Start()
        o = t.GetFailureHandlingOptions()
        o.SetFailuresPreprocessor(Revisar())
        o.SetClearAfterRollback(True)
        t.SetFailureHandlingOptions(o)
        try:
            accion()
        except Exception:
            t.RollBack()
            raise
        if t.Commit() != DB.TransactionStatus.Committed:
            raise Exception('Revit no acepto la etapa ' + nombre)
        anotar(u'etapa lista: ' + nombre)

    # ---------- cada pieza guarda su codigo, partida, decision y estado
    CAMPOS = [P + u'ID', P + u'Partida', P + u'Decision', P + u'Estado']
    CATS = [CAT.OST_Walls, CAT.OST_Floors, CAT.OST_Doors, CAT.OST_Windows, CAT.OST_Roofs]
    REG = []

    def crear_parametros():
        antes = app.SharedParametersFilename
        ruta = D + u'\\parametros_compartidos.txt'
        codecs.open(ruta, 'w', 'utf-8').close()
        try:
            app.SharedParametersFilename = ruta
            g = app.OpenSharedParameterFile().Groups.Create(u'OBRA')
            cs = app.Create.NewCategorySet()
            for c in CATS:
                cs.Insert(DB.Category.GetCategory(doc, c))
            for n in CAMPOS:
                df = g.Definitions.Create(DB.ExternalDefinitionCreationOptions(n, DB.SpecTypeId.String.Text))
                doc.ParameterBindings.Insert(df, app.Create.NewInstanceBinding(cs), DB.GroupTypeId.IdentityData)
        finally:
            app.SharedParametersFilename = antes      # se deja como estaba

    def marcar(e, clase, r, tipo):
        for n, v in zip(CAMPOS, [r[u'id'], r[u'partida'], r[u'decision'], d.estado(r)]):
            e.LookupParameter(n).Set(v)
        REG.append((e, clase, r, tipo))

    # ---------- niveles, ejes, materiales y tipos
    NIV = {}

    def niveles_ejes():
        lv = sorted(todos(DB.Level), key=lambda e: e.Elevation)
        for i, r in enumerate(d.t[u'niveles']):
            e = lv[0] if i == 0 else DB.Level.Create(doc, ft(num(r[u'z'])))
            e.Name = P + r[u'nivel']
            NIV[r[u'nivel']] = e
        for e in lv[1:]:
            doc.Delete(e.Id)
        for r in d.t[u'ejes']:
            x1, y1, x2, y2 = cu.xy(r)
            g = DB.Grid.Create(doc, DB.Line.CreateBound(pt(x1, y1), pt(x2, y2)))
            g.Name = r[u'eje']

    BASE = d.t[u'niveles'][0][u'nivel']
    MAT, TIPOS = {}, {}

    # Color segun una palabra del nombre: vale la primera que aparece. Sin amarillo ni naranjo, que son de "3D certeza".
    COLORES = ((u'cubierta', (120, 145, 165)), (u'pobre', (150, 145, 135)), (u'hormigon', (190, 190, 185)),
               (u'yeso', (240, 238, 230)), (u'plancha', (205, 215, 205)), (u'tablero', (170, 135, 100)),
               (u'estructura', (150, 115, 85)))

    def material(n):
        if n not in MAT:
            m = doc.GetElement(DB.Material.Create(doc, P + n))
            c = [c for k, c in COLORES if k in n.lower()] or [(200, 200, 200)]
            m.Color = DB.Color(*c[0])       # sin esto Revit lo deja negro
            MAT[n] = m.Id
        return MAT[n]

    FUN = {u'E': DB.MaterialFunctionAssignment.Structure, u'S2': DB.MaterialFunctionAssignment.Substrate,
           u'T': DB.MaterialFunctionAssignment.Finish1, u'T2': DB.MaterialFunctionAssignment.Finish2}

    def tipo(n, clase):
        """Tipo propio con las capas de tipos.csv, de exterior a interior o de arriba hacia abajo."""
        if (n, clase) in TIPOS:
            return TIPOS[(n, clase)]
        if clase == u'muro':
            base = [t for t in todos(DB.WallType) if nom(t) == u'Generic - 200mm'][0]
        elif clase == u'losa':
            base = [t for t in todos(DB.FloorType) if nom(t) == u'Generic Floor - 400mm'][0]
        else:
            base = [t for t in todos(DB.RoofType) if t.GetCompoundStructure() is not None][0]
        capas = d.tipos[n]
        ls = List[DB.CompoundStructureLayer]()
        for m, mm, f in capas:
            ls.Add(DB.CompoundStructureLayer(ft(mm / 1000.0), FUN[f], material(m)))
        cs = DB.CompoundStructure.CreateSimpleCompoundStructure(ls)
        i = [k for k, c in enumerate(capas) if c[2] == u'E'][0]
        cs.SetNumberOfShellLayers(DB.ShellLayerType.Exterior, i)
        cs.SetNumberOfShellLayers(DB.ShellLayerType.Interior, len(capas) - 1 - i)
        if clase != u'muro':
            cs.EndCap = DB.EndCapCondition.NoEndCap      # losas y cubiertas no aceptan otra cosa
        t = base.Duplicate(P + n)
        t.SetCompoundStructure(cs)
        TIPOS[(n, clase)] = t
        return t

    # ---------- piezas
    def losas():
        for r in d.filas(u'losas'):
            x1, y1, x2, y2 = cu.xy(r)
            e = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
            lz = DB.CurveLoop()
            for i in range(4):
                lz.Append(DB.Line.CreateBound(pt(*e[i]), pt(*e[(i + 1) % 4])))
            ls = List[DB.CurveLoop]()
            ls.Add(lz)
            f = DB.Floor.Create(doc, ls, tipo(r[u'tipo'], u'losa').Id, NIV[BASE].Id)
            f.get_Parameter(BIP.FLOOR_HEIGHTABOVELEVEL_PARAM).Set(ft(val(r[u'z_superior'])) - NIV[BASE].Elevation)
            marcar(f, u'Losa', r, r[u'tipo'])

    MUROS = {}

    def muros():
        for r in d.filas(u'muros'):
            x1, y1, x2, y2 = cu.xy(r)
            t, zb = tipo(r[u'tipo'], u'muro'), val(r[u'base'])
            za, zc = d.tope(r[u'tope'], y1), d.tope(r[u'tope'], y2)
            nv = NIV.get(r[u'base'], NIV[BASE])
            if abs(za - zc) < .002:
                w = DB.Wall.Create(doc, DB.Line.CreateBound(pt(x1, y1), pt(x2, y2)), t.Id, nv.Id, ft(za - zb),
                                   ft(zb) - nv.Elevation, False, False)
            else:                                        # sube con la pendiente del techo
                e = [pt(x1, y1, zb), pt(x2, y2, zb), pt(x2, y2, zc), pt(x1, y1, za)]
                cs = List[DB.Curve]()
                for i in range(4):
                    cs.Add(DB.Line.CreateBound(e[i], e[(i + 1) % 4]))
                w = DB.Wall.Create(doc, cs, t.Id, nv.Id, False)
            doc.Regenerate()
            # la primera capa (exterior) queda a la izquierda del sentido 1 -> 2
            if w.Orientation.X * -(y2 - y1) + w.Orientation.Y * (x2 - x1) < 0:
                w.Flip()
            marcar(w, u'Muro', r, r[u'tipo'])
            MUROS[r[u'id']] = (w, nv, zb)

    def vanos():
        hechos = {}
        for r in d.filas(u'vanos'):
            an, al, ap = num(r[u'ancho']), num(r[u'alto']), num(r[u'antepecho'])
            puerta = r[u'clase'] == u'P'
            n = P + u'%s %dx%d' % (r[u'codigo'], round(an * 100), round(al * 100))
            if n not in hechos:
                fam = u'M_Single-Flush' if puerta else u'M_Fixed'
                f = [x for x in todos(DB.Family) if nom(x) == fam][0]
                s = doc.GetElement(list(f.GetFamilySymbolIds())[0]).Duplicate(n)
                for k, v in ((u'Width', an), (u'Height', al)):
                    s.LookupParameter(k).Set(ft(v))
                s.Activate()
                doc.Regenerate()
                hechos[n] = s
            w, nv, zb = MUROS[r[u'muro']]
            e = doc.Create.NewFamilyInstance(pt(num(r[u'x']), num(r[u'y']), zb + ap), hechos[n], w, nv,
                                             DB.Structure.StructuralType.NonStructural)
            e.get_Parameter(BIP.INSTANCE_SILL_HEIGHT_PARAM).Set(ft(zb + ap) - nv.Elevation)
            marcar(e, u'Puerta' if puerta else u'Ventana', r, r[u'codigo'])

    def cubiertas():
        for r in d.filas(u'cubiertas'):
            x1, y1, x2, y2 = cu.xy(r)
            p = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]      # el primer lado es el alero bajo
            ca = DB.CurveArray()
            for i in range(4):
                ca.Append(DB.Line.CreateBound(pt(*p[i]), pt(*p[(i + 1) % 4])))
            ref = clr.Reference[DB.ModelCurveArray](DB.ModelCurveArray())
            f = doc.Create.NewFootPrintRoof(ca, NIV[r[u'nivel']], tipo(r[u'tipo'], u'cubierta'), ref)
            for i, c in enumerate(ref.Value):
                f.set_DefinesSlope(c, i == 0)
                if i == 0:
                    f.set_SlopeAngle(c, num(r[u'pendiente']))
            doc.Regenerate()
            hay = f.get_BoundingBox(None).Min.Z               # se lleva la cara de abajo a su altura
            k = f.get_Parameter(BIP.ROOF_LEVEL_OFFSET_PARAM)
            k.Set(k.AsDouble() + ft(val(r[u'z_bajo'])) - hay)
            marcar(f, u'Cubierta', r, r[u'tipo'])

    # ---------- vistas 3D: modelo, sin techo y certeza de las decisiones
    VISTAS = {}

    def vistas():
        fam3 = [t for t in todos(DB.ViewFamilyType) if t.ViewFamily == DB.ViewFamily.ThreeDimensional][0]
        cats = List[DB.ElementId]()
        for c in CATS:
            cats.Add(DB.ElementId(c))
        solido = [p for p in todos(DB.FillPatternElement) if p.GetFillPattern().IsSolidFill][0]
        pid = [s.Id for s in todos(DB.SharedParameterElement) if nom(s) == P + u'Estado'][0]
        filtros = []
        for txt, c in ((u'SUPUESTO', (250, 200, 60)), (u'POR CONFIRMAR', (235, 110, 60))):
            rg = DB.ParameterFilterRuleFactory.CreateBeginsWithRule(pid, txt)
            fl = DB.ParameterFilterElement.Create(doc, P + u'Estado ' + txt, cats, DB.ElementParameterFilter(rg))
            g = DB.OverrideGraphicSettings()
            g.SetSurfaceForegroundPatternId(solido.Id)
            g.SetSurfaceForegroundPatternColor(DB.Color(*c))
            filtros.append((fl.Id, g))
        techo = [x[0].Id for x in REG if x[1] == u'Cubierta']
        for n, dire, ocultar, certeza in ((u'3D modelo', (-1, 1.2, -.9), [], False),
                                          (u'3D sin techo', (-1, 1.2, -2.2), techo, False),
                                          (u'3D certeza', (-1, 1.2, -.9), [], True)):
            v = DB.View3D.CreateIsometric(doc, fam3.Id)
            v.Name = P + n
            f = DB.XYZ(*dire).Normalize()
            up = DB.XYZ.BasisZ.Subtract(f.Multiply(f.Z)).Normalize()
            v.SetOrientation(DB.ViewOrientation3D(DB.XYZ(0, 0, 0), up, f))
            v.DisplayStyle = DB.DisplayStyle.ShadingWithEdges
            for c in (CAT.OST_Levels, CAT.OST_Grids):
                v.SetCategoryHidden(DB.ElementId(c), True)
            ids = List[DB.ElementId]()
            for i in ocultar:
                ids.Add(i)
            if ids.Count:
                v.HideElements(ids)
            if certeza:
                for i, g in filtros:
                    v.AddFilter(i)
                    v.SetFilterOverrides(i, g)
            VISTAS[n] = v.Id

    transaccion('Parametros', crear_parametros)
    transaccion('Niveles y ejes', niveles_ejes)
    transaccion('Losas y fundaciones', losas)
    transaccion('Muros', muros)
    transaccion('Puertas y ventanas', vanos)
    transaccion('Cubiertas', cubiertas)
    transaccion('Vistas', vistas)

    # ---------- cantidades netas leidas del modelo, y comparacion con el ensayo
    def med(e, b):
        p = e.get_Parameter(b)
        return p.AsDouble() if p is not None else 0.0
    calculadas = cu.ensayo(d)
    porid = dict((p[u'id'], p) for p in calculadas)
    piezas = []
    for e, clase, r, t in REG:
        if clase in (u'Puerta', u'Ventana'):              # el area del vano sale de la tabla
            a, v, lg = porid[r[u'id']][u'area_m2'], 0.0, 0.0
        else:
            a = med(e, BIP.HOST_AREA_COMPUTED) * .3048 ** 2
            v = med(e, BIP.HOST_VOLUME_COMPUTED) * .3048 ** 3
            lg = med(e, BIP.CURVE_ELEM_LENGTH) * .3048
        piezas.append(dict(zip(cu.CAMPOS, [clase, r[u'id'], t, r[u'partida'], r[u'decision'], d.estado(r), lg, a, v])))
    cu.guardar(d, piezas, D)
    anotar(u'piezas: %d' % len(REG))
    for x in cu.comparar(calculadas, piezas, d.par[u'TOLERANCIA']):
        anotar(u'REVISAR ' + x)
    for k, n in AVISOS.items():
        anotar(u'aviso de Revit x%d: %s' % (n, k))

    o = DB.SaveAsOptions()
    o.OverwriteExistingFile = True
    doc.SaveAs(D + u'\\resultado.rvt', o)
    anotar(u'guardado')
    for n, i in VISTAS.items():
        try:
            im = DB.ImageExportOptions()
            im.ExportRange = DB.ExportRange.SetOfViews
            ids = List[DB.ElementId]()
            ids.Add(i)
            im.SetViewsAndSheets(ids)
            im.FilePath = D + u'\\foto'
            im.HLRandWFViewsFileType = DB.ImageFileType.PNG
            im.ShadowViewsFileType = DB.ImageFileType.PNG
            im.ZoomType = DB.ZoomFitType.FitToPage
            im.PixelSize = 2000
            doc.ExportImage(im)
        except Exception as err:
            anotar(u'sin foto de %s: %s' % (n, err))
    doc.Close(False)
    anotar(u'FIN CORRECTO')
except Exception:
    e = traceback.format_exc()
    anotar(u'ERROR ' + (e.decode('utf-8', 'replace') if isinstance(e, bytes) else e))
