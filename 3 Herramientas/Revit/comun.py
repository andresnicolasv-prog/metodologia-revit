# -*- coding: utf-8 -*-
"""Funciones comunes para los scripts de modelado con pyRevit. Todas las medidas en metros, coordenadas del plano.

Comentario de cada pieza: "Partida | detalle | cantidad unidad". Sirve para armar las tablas de cubicacion.
"""
import math
import re
import sys
from pyrevit import revit, DB, forms, script
from System.Collections.Generic import List

X0, Y0 = 0.0, 0.0               # DEFINIR: punto del plano que sera el origen de Revit
P = u'Obra '                     # DEFINIR: prefijo de todo lo creado
BIP = DB.BuiltInParameter
CAT = DB.BuiltInCategory


def ft(m):
    return m / 0.3048


def pt(p):
    return DB.XYZ(ft(p[0] - X0), ft(p[1] - Y0), ft(p[2]))


def nombre(e):
    try:
        return e.Name
    except AttributeError:
        return DB.Element.Name.__get__(e)


def todos(clase):
    return list(DB.FilteredElementCollector(revit.doc).OfClass(clase))


def nota_de(e):
    p = e.get_Parameter(BIP.ALL_MODEL_INSTANCE_COMMENTS)
    return (p.AsString() or u'') if p is not None else u''


_materiales = {}


def material(nom):
    if nom not in _materiales:
        hay = [m.Id for m in todos(DB.Material) if nombre(m) == P + nom]
        _materiales[nom] = hay[0] if hay else DB.Material.Create(revit.doc, P + nom)
    return _materiales[nom]


# ---------------- SOLIDOS ----------------
def _lazo(puntos):
    l = DB.CurveLoop()
    for i in range(len(puntos)):
        l.Append(DB.Line.CreateBound(puntos[i], puntos[(i + 1) % len(puntos)]))
    return l


def _extruir(lazos, direccion, largo_ft, mat):
    lista = List[DB.CurveLoop]()
    for l in lazos:
        lista.Add(l)
    op = DB.SolidOptions(material(mat), DB.ElementId.InvalidElementId)
    return DB.GeometryCreationUtilities.CreateExtrusionGeometry(lista, direccion, largo_ft, op)


def rect(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def prisma(vertices, z1, z2, mat):
    """Extrusion vertical de un contorno en planta."""
    return _extruir([_lazo([pt((x, y, z1)) for x, y in vertices])], DB.XYZ.BasisZ, ft(z2 - z1), mat)


def caja(x1, y1, x2, y2, z1, z2, mat):
    return prisma(rect(min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)), z1, z2, mat)


def perfil(puntos, hasta, mat):
    """Extrusion de un contorno plano 3D; 'hasta' es a donde llega su primer punto."""
    v = [pt(p) for p in puntos]
    d = pt(hasta) - v[0]
    return _extruir([_lazo(v)], d.Normalize(), d.GetLength(), mat)


def barra(p1, p2, ancho, alto, mat, e=None):
    """Barra rectangular. ancho: horizontal; alto: el otro lado; e: espesor si es tubular."""
    a, b = pt(p1), pt(p2)
    d = (b - a).Normalize()
    u = DB.XYZ.BasisX if abs(d.Z) > 0.999 else DB.XYZ.BasisZ.CrossProduct(d).Normalize()
    v = d.CrossProduct(u).Normalize()
    lazos = []
    for r in ([0.0] if e is None else [0.0, e]):
        w, h = ft(ancho / 2.0 - r), ft(alto / 2.0 - r)
        lazos.append(_lazo([a + u.Multiply(i * w) + v.Multiply(j * h)
                            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
    return _extruir(lazos, d, (b - a).GetLength(), mat)


def tubo(p1, p2, diam, mat):
    """Cilindro macizo entre dos puntos."""
    a, b = pt(p1), pt(p2)
    d = (b - a).Normalize()
    u = DB.XYZ.BasisX if abs(d.Z) > 0.999 else DB.XYZ.BasisZ.CrossProduct(d).Normalize()
    v = d.CrossProduct(u).Normalize()
    l = DB.CurveLoop()
    for k in range(2):
        l.Append(DB.Arc.Create(a, ft(diam / 2.0), k * math.pi, (k + 1) * math.pi, u, v))
    return _extruir([l], d, (b - a).GetLength(), mat)


def largo(p1, p2):
    return math.sqrt(sum((b - a) ** 2 for a, b in zip(p1, p2)))


def superficie(v):
    return abs(sum(v[i][0] * v[(i + 1) % len(v)][1] - v[(i + 1) % len(v)][0] * v[i][1]
                   for i in range(len(v)))) / 2.0


# ---------------- ELEMENTOS ----------------
def crear(cat, solidos, nota):
    """Un elemento DirectShape con sus solidos y su comentario."""
    doc = revit.doc
    c = DB.ElementId(cat)
    if not DB.DirectShape.IsValidCategoryId(c, doc):
        c = DB.ElementId(CAT.OST_GenericModel)
    formas = List[DB.GeometryObject]()
    for s in solidos:
        formas.Add(s)
    e = DB.DirectShape.CreateElement(doc, c)
    e.SetShape(formas)
    e.get_Parameter(BIP.ALL_MODEL_INSTANCE_COMMENTS).Set(nota)
    return e


class Revisar(DB.IFailuresPreprocessor):
    # ante un error deshace solo esa parte, sin ventanas emergentes
    def __init__(self):
        self.motivo = u''

    def PreprocessFailures(self, acceso):
        for f in list(acceso.GetFailureMessages()):
            if f.GetSeverity() == DB.FailureSeverity.Warning:
                acceso.DeleteWarning(f)
            else:
                self.motivo = f.GetDescriptionText()
                return DB.FailureProcessingResult.ProceedWithRollBack
        return DB.FailureProcessingResult.Continue


def intentar(accion):
    t = DB.Transaction(revit.doc, 'Obra elemento')
    t.Start()
    op = t.GetFailureHandlingOptions()
    revisar = Revisar()
    op.SetFailuresPreprocessor(revisar)
    op.SetClearAfterRollback(True)
    t.SetFailureHandlingOptions(op)
    try:
        accion()
    except Exception as e:
        linea = sys.exc_info()[2]
        while linea.tb_next is not None:
            linea = linea.tb_next
        t.RollBack()
        _materiales.clear()         # los materiales creados aqui tambien se deshicieron
        return u'{} (linea {})'.format(e, linea.tb_lineno)
    if t.Commit() != DB.TransactionStatus.Committed:
        _materiales.clear()
        return revisar.motivo or 'Revit no pudo crear el elemento'
    return None


def ejecutar(numero, titulo, marca, partes):
    """Crea cada parte por separado. partes: lista de (nombre, funcion). Informa las que fallan."""
    if [e for e in todos(DB.DirectShape) if nota_de(e).startswith(marca)]:
        forms.alert(u'{}: ya existe en el modelo.'.format(titulo), exitscript=True)
    _materiales.clear()
    fallas = []
    grupo = DB.TransactionGroup(revit.doc, 'Obra paso {}'.format(numero))
    grupo.Start()
    try:
        for nom, accion in partes:
            error = intentar(accion)
            if error:
                fallas.append(u'{}: {}'.format(nom, error))
    except Exception:
        if grupo.GetStatus() == DB.TransactionStatus.Started:
            grupo.RollBack()
        raise
    grupo.Assimilate()
    out = script.get_output()
    out.print_md(u'## Paso {}: {} - {} de {} partes creadas'.format(
        numero, titulo, len(partes) - len(fallas), len(partes)))
    for f in fallas:
        out.print_md(u'- **No se creo** ' + f)
    return out


# ---------------- LECTURA DE RECINTOS Y VANOS ----------------
def vanos(cat):
    """((x, y), direccion del muro, tipo, ancho, alto) de cada puerta o ventana."""
    lista = []
    for d in DB.FilteredElementCollector(revit.doc).OfCategory(
            cat).WhereElementIsNotElementType().ToElements():
        if d.Host is None or not hasattr(d.Location, 'Point'):
            continue
        q, t = d.Location.Point, d.HandOrientation
        # el tipo lleva la medida en su nombre, en cm: 'Obra P1 95x200'
        m = re.search(r'(\d+)x(\d+)', nombre(d.Symbol))
        ancho, alto = [int(v) / 100.0 for v in m.groups()] if m else (.90, 2.00)
        lista.append(((q.X * .3048 + X0, q.Y * .3048 + Y0), (t.X, t.Y), nombre(d.Symbol), ancho, alto))
    return lista


def recintos():
    return [r for r in DB.FilteredElementCollector(revit.doc).OfCategory(
        CAT.OST_Rooms).WhereElementIsNotElementType().ToElements() if r.Area > 0]


def lados(r):
    """Lazos de tramos (p, q, es_muro) de un recinto; se recorren con el interior a la izquierda."""
    op = DB.SpatialElementBoundaryOptions()
    op.SpatialElementBoundaryLocation = DB.SpatialElementBoundaryLocation.Finish
    lazos = []
    for lazo in r.GetBoundarySegments(op):
        tramos = []
        for s in lazo:
            c = s.GetCurve()
            a, b = c.GetEndPoint(0), c.GetEndPoint(1)
            e = revit.doc.GetElement(s.ElementId)
            tramos.append(((a.X * .3048 + X0, a.Y * .3048 + Y0), (b.X * .3048 + X0, b.Y * .3048 + Y0),
                           isinstance(e, DB.Wall)))
        lazos.append(tramos)
    return orientar(lazos)


def area_firmada(tramos):
    return sum(p[0] * q[1] - q[0] * p[1] for p, q, m in tramos) / 2.0


def orientar(lazos):
    """El lazo mayor queda antihorario y los interiores horarios."""
    mayor = max(range(len(lazos)), key=lambda i: abs(area_firmada(lazos[i])))
    salida = []
    for i, l in enumerate(lazos):
        if (area_firmada(l) > 0) != (i == mayor):
            l = [(q, p, m) for p, q, m in reversed(l)]
        salida.append(l)
    return salida


def sin_puertas(p, q, listado):
    """Tramos de p-q que quedan al quitar los vanos de puerta."""
    L = largo(p, q)
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    cortes = []
    for (x, y), (tx, ty), tipo, ancho, alto in listado:
        if abs(tx * uy - ty * ux) > .1 or abs((x - p[0]) * uy - (y - p[1]) * ux) > .25:
            continue
        d = (x - p[0]) * ux + (y - p[1]) * uy
        if -ancho / 2 < d < L + ancho / 2:
            cortes.append((d - ancho / 2, d + ancho / 2))
    tramos, a = [], 0.0
    for c, d in sorted(cortes):
        if c - a > .02:
            tramos.append((a, c))
        a = max(a, d)
    if L - a > .02:
        tramos.append((a, L))
    return [((p[0] + ux * a, p[1] + uy * a), (p[0] + ux * b, p[1] + uy * b)) for a, b in tramos]
