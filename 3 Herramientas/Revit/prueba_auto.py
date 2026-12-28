# -*- coding: utf-8 -*-
# Prueba: abrir una copia, medir, crear un muro, guardar con otro nombre. Sin clics.
import traceback
D = r'@@CARPETA@@'
L = []


def anotar(t):
    L.append(t)
    f = open(D + r'\resultado.txt', 'w')
    f.write('\n'.join(L))
    f.close()


try:
    anotar('inicio')
    from Autodesk.Revit import DB
    app = __revit__.Application
    anotar('version ' + str(app.VersionBuild))
    doc = app.OpenDocumentFile(D + r'\copia.rvt')
    anotar('abierto')

    def muros():
        return list(DB.FilteredElementCollector(doc).OfClass(DB.Wall).WhereElementIsNotElementType())
    m = muros()
    anotar('muros antes %d' % len(m))
    t = DB.Transaction(doc, 'Prueba automatica')
    t.Start()
    c = DB.Line.CreateBound(DB.XYZ(200, 200, 0), DB.XYZ(210, 200, 0))
    DB.Wall.Create(doc, c, m[0].GetTypeId(), m[0].LevelId, 8.0, 0.0, False, False)
    anotar('transaccion ' + str(t.Commit()))
    o = DB.SaveAsOptions()
    o.OverwriteExistingFile = True
    doc.SaveAs(D + r'\resultado.rvt', o)
    anotar('muros despues %d' % len(muros()))
    doc.Close(False)
    anotar('FIN CORRECTO')
except Exception:
    anotar('ERROR ' + traceback.format_exc())
