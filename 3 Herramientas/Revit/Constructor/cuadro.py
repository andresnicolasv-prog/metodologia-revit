# -*- coding: utf-8 -*-
# Lee y revisa las tablas de "datos" y calcula el cuadro de cantidades. No necesita Revit.
# Ensayo antes de construir (Python 3):   python cuadro.py
# Tambien lo usa construir_modelo.py, por eso debe funcionar en IronPython 2.7.
import codecs
import math
import os
import sys

try:
    texto = unicode
except NameError:
    texto = str

TABLAS = [u'parametros', u'niveles', u'ejes', u'decisiones', u'tipos', u'losas', u'muros', u'vanos', u'cubiertas',
          u'itemizado', u'perdidas']
ESTADOS = (u'DECIDIDO', u'SUPUESTO', u'POR CONFIRMAR')
MEDIDAS = (u'largo_m', u'area_m2', u'volumen_m3', u'un')
SIN = u'SIN PARTIDA'
CAMPOS = [u'clase', u'id', u'tipo', u'partida', u'decision', u'estado', u'largo_m', u'area_m2', u'volumen_m3']


def num(t):
    return float(texto(t).strip().replace(u',', u'.'))


def leer_csv(ruta):
    f = codecs.open(ruta, 'r', 'utf-8-sig')
    filas = [r.rstrip(u'\r\n').split(u';') for r in f.readlines() if r.strip()]
    f.close()
    for i, x in enumerate(filas):
        if len(x) != len(filas[0]):
            raise ValueError(u'%s, linea %d: tiene %d columnas y deben ser %d' % (
                os.path.basename(ruta), i + 1, len(x), len(filas[0])))
    return [dict(zip(filas[0], [c.strip() for c in x])) for x in filas[1:]]


def escribir_csv(ruta, columnas, filas):
    f = codecs.open(ruta, 'w', 'utf-8-sig')
    f.write(u'\r\n'.join([u';'.join(columnas)] + [u';'.join([forma(x[c]) for c in columnas]) for x in filas]))
    f.close()


def forma(v):
    return (u'%.4f' % v).rstrip(u'0').rstrip(u'.') if isinstance(v, float) else texto(v)


class Datos(object):
    def __init__(self, carpeta):
        self.t = dict((n, leer_csv(os.path.join(carpeta, n + u'.csv'))) for n in TABLAS)
        self.par = dict((r[u'clave'], num(r[u'valor'])) for r in self.t[u'parametros'])
        for r in self.t[u'niveles']:
            self.par[r[u'nivel']] = num(r[u'z'])
        self.dec = dict((r[u'codigo'], r) for r in self.t[u'decisiones'])
        self.tipos = {}
        for r in self.t[u'tipos']:
            capas = [c.split(u':') for c in r[u'capas'].split(u'|')]
            self.tipos[r[u'tipo']] = [(c[0].strip(), num(c[1]), c[2].strip()) for c in capas]

    def val(self, t):
        """Numero escrito en la tabla, o nombre de un parametro o nivel."""
        return self.par[t] if t in self.par else num(t)

    def filas(self, tabla):
        """Filas cuya decision esta activa (1)."""
        return [r for r in self.t[tabla] if self.dec[r[u'decision']][u'activa'] == u'1']

    def estado(self, r):
        return self.dec[r[u'decision']][u'estado']

    def espesor(self, tipo):
        return sum([c[1] for c in self.tipos[tipo]]) / 1000.0

    def tope(self, t, y):
        """Altura fija, o TECHO:<id> para llegar a la cara inferior de esa cubierta."""
        if not t.startswith(u'TECHO:'):
            return self.val(t)
        c = [r for r in self.t[u'cubiertas'] if r[u'id'] == t[6:]][0]
        return self.val(c[u'z_bajo']) + num(c[u'pendiente']) * (y - num(c[u'y1']))


def xy(r):
    return [num(r[k]) for k in (u'x1', u'y1', u'x2', u'y2')]


def revisar(d):
    """Errores de las tablas. Lista vacia = se puede construir."""
    mal = []
    for r in d.t[u'decisiones']:
        if r[u'activa'] not in (u'0', u'1'):
            mal.append(u'decision %s: activa debe ser 1 o 0' % r[u'codigo'])
        if r[u'estado'] not in ESTADOS:
            mal.append(u'decision %s: estado desconocido "%s"' % (r[u'codigo'], r[u'estado']))
    if num(d.t[u'niveles'][0][u'z']) != 0:
        mal.append(u'niveles: el primero debe estar en 0')
    for n, c in d.tipos.items():
        if len([1 for x in c if x[2] == u'E']) != 1 or [x for x in c if x[2] not in (u'E', u'S2', u'T', u'T2')]:
            mal.append(u'tipo %s: debe tener una sola capa E; las otras son S2, T o T2' % n)
    partidas = [r[u'partida'] for r in d.t[u'itemizado']]
    for p in set(partidas):
        if partidas.count(p) > 1:
            mal.append(u'itemizado: la partida %s esta repetida' % p)
    perdidas = [r[u'clave'] for r in d.t[u'perdidas']]
    for r in d.t[u'itemizado']:
        if r[u'perdida'] not in perdidas:
            mal.append(u'itemizado %s: no existe la perdida "%s"' % (r[u'partida'], r[u'perdida']))
        if r[u'medida'] not in MEDIDAS and r[u'cantidad'] != u'GL':
            mal.append(u'itemizado %s: medida desconocida "%s"' % (r[u'partida'], r[u'medida']))
    vistos = set()
    for tabla in (u'losas', u'muros', u'vanos', u'cubiertas'):
        for r in d.t[tabla]:
            q = u'%s %s: ' % (tabla, r[u'id'])
            if r[u'id'] in vistos:
                mal.append(q + u'id repetido')
            vistos.add(r[u'id'])
            if r[u'decision'] not in d.dec:
                mal.append(q + u'no existe la decision ' + r[u'decision'])
            if r[u'partida'] != SIN and r[u'partida'] not in partidas:
                mal.append(q + u'no existe la partida ' + r[u'partida'])
            if tabla != u'vanos' and r[u'tipo'] not in d.tipos:
                mal.append(q + u'no existe el tipo ' + r[u'tipo'])
    techos = [r[u'id'] for r in d.t[u'cubiertas'] if r[u'decision'] in d.dec and d.dec[r[u'decision']][u'activa'] == u'1']
    for r in d.t[u'muros']:
        if r[u'tope'].startswith(u'TECHO:') and r[u'tope'][6:] not in techos:
            mal.append(u'muros %s: su cubierta no existe o esta apagada' % r[u'id'])
    if mal:
        return mal
    muros = dict((r[u'id'], r) for r in d.filas(u'muros'))
    for r in muros.values():
        x1, y1, x2, y2 = xy(r)
        if math.hypot(x2 - x1, y2 - y1) < .05 or min(d.tope(r[u'tope'], y1), d.tope(r[u'tope'], y2)) <= d.val(r[u'base']):
            mal.append(u'muros %s: largo o altura no validos' % r[u'id'])
    for tabla in (u'losas', u'cubiertas'):
        for r in d.filas(tabla):
            x1, y1, x2, y2 = xy(r)
            if x2 <= x1 or y2 <= y1:
                mal.append(u'%s %s: x2 e y2 deben ser mayores que x1 e y1' % (tabla, r[u'id']))
    losas = d.filas(u'losas')
    for i, a in enumerate(losas):
        for b in losas[i + 1:]:
            p, q = xy(a), xy(b)
            za, zb = d.val(a[u'z_superior']), d.val(b[u'z_superior'])
            if (min(p[2], q[2]) - max(p[0], q[0]) > .001 and min(p[3], q[3]) - max(p[1], q[1]) > .001 and
                    min(za, zb) - max(za - d.espesor(a[u'tipo']), zb - d.espesor(b[u'tipo'])) > .001):
                mal.append(u'losas %s y %s se cruzan: se contaria dos veces' % (a[u'id'], b[u'id']))
    for r in d.filas(u'vanos'):
        if r[u'muro'] not in muros:
            mal.append(u'vanos %s: su muro no existe o esta apagado' % r[u'id'])
            continue
        w = muros[r[u'muro']]
        x1, y1, x2, y2 = xy(w)
        lg = math.hypot(x2 - x1, y2 - y1)
        dx, dy = num(r[u'x']) - x1, num(r[u'y']) - y1
        a = (dx * (x2 - x1) + dy * (y2 - y1)) / lg
        fuera = abs(dx * (y2 - y1) - dy * (x2 - x1)) / lg
        m = num(r[u'ancho']) / 2
        if fuera > .01 or a - m < 0 or a + m > lg:
            mal.append(u'vanos %s: no cae dentro del muro %s' % (r[u'id'], r[u'muro']))
            continue
        alto = min([d.tope(w[u'tope'], y1 + (y2 - y1) * k / lg) for k in (a - m, a + m)]) - d.val(w[u'base'])
        if num(r[u'antepecho']) + num(r[u'alto']) > alto:
            mal.append(u'vanos %s: es mas alto que el muro' % r[u'id'])
    return mal


def ensayo(d):
    """Cantidades netas calculadas solo con las tablas, pieza por pieza."""
    sal = []

    def pone(clase, r, tipo, largo=0.0, area=0.0, volumen=0.0):
        sal.append(dict(zip(CAMPOS, [clase, r[u'id'], tipo, r[u'partida'], r[u'decision'], d.estado(r),
                                     largo, area, volumen])))
    for r in d.filas(u'losas'):
        x1, y1, x2, y2 = xy(r)
        a = (x2 - x1) * (y2 - y1)
        pone(u'Losa', r, r[u'tipo'], 0.0, a, a * d.espesor(r[u'tipo']))
    huecos = {}
    for r in d.filas(u'vanos'):
        a = num(r[u'ancho']) * num(r[u'alto'])
        huecos[r[u'muro']] = huecos.get(r[u'muro'], 0.0) + a
        pone(u'Puerta' if r[u'clase'] == u'P' else u'Ventana', r, r[u'codigo'], 0.0, a)
    for r in d.filas(u'muros'):
        x1, y1, x2, y2 = xy(r)
        lg = math.hypot(x2 - x1, y2 - y1)
        alto = (d.tope(r[u'tope'], y1) + d.tope(r[u'tope'], y2)) / 2 - d.val(r[u'base'])
        a = lg * alto - huecos.get(r[u'id'], 0.0)
        pone(u'Muro', r, r[u'tipo'], lg, a, a * d.espesor(r[u'tipo']))
    for r in d.filas(u'cubiertas'):
        x1, y1, x2, y2 = xy(r)
        a = (x2 - x1) * (y2 - y1) * math.sqrt(1 + num(r[u'pendiente']) ** 2)
        pone(u'Cubierta', r, r[u'tipo'], 0.0, a, a * d.espesor(r[u'tipo']))
    return sal


def suma(piezas, medida):
    return float(len(piezas)) if medida == u'un' else sum([p[medida] for p in piezas])


def cuadro(d, piezas):
    """Una linea por partida: neta, perdida, final, itemizado, diferencia y estado."""
    per = dict((r[u'clave'], num(r[u'porcentaje'])) for r in d.t[u'perdidas'])
    iguales = {}
    for r in d.t[u'itemizado']:
        if r[u'cantidad'] not in (u'GL', u'VACIO') and r[u'unidad'] != u'un' and num(r[u'cantidad']) > 0:
            iguales.setdefault((num(r[u'cantidad']), r[u'unidad']), []).append(r[u'partida'])
    sal = []
    for r in d.t[u'itemizado']:
        mias = [p for p in piezas if p[u'partida'] == r[u'partida']]
        pct = per[r[u'perdida']]
        aviso = []
        if r[u'cantidad'] == u'GL':
            neta, final, dif, estado = 1.0, 1.0, u'-', u'Global'
        elif not mias:
            neta, final, dif, estado = u'-', u'-', u'-', u'Falta'
        else:
            neta = suma(mias, r[u'medida'])
            final = neta * (1 + pct / 100)
            dif = u'-' if r[u'cantidad'] == u'VACIO' else neta - num(r[u'cantidad'])
            estado = u'Lista' if not [p for p in mias if p[u'estado'] != u'DECIDIDO'] else u'Confirmar'
        if r[u'cantidad'] not in (u'GL', u'VACIO'):
            otras = [p for p in iguales.get((num(r[u'cantidad']), r[u'unidad']), []) if p != r[u'partida']]
            if otras:
                aviso.append(u'Misma cantidad que %s: revisar si se cobra dos veces' % u', '.join(otras))
        sal.append({u'partida': r[u'partida'], u'descripcion': r[u'descripcion'], u'unidad': r[u'unidad'],
                    u'neta': neta, u'perdida %': pct, u'final': final, u'itemizado': r[u'cantidad'],
                    u'diferencia': dif, u'estado': estado, u'aviso': u'. '.join(aviso)})
    return sal


COLUMNAS = [u'partida', u'descripcion', u'unidad', u'neta', u'perdida %', u'final', u'itemizado', u'diferencia',
            u'estado', u'aviso']


def comparar(calculadas, medidas, tolerancia):
    """Piezas en que Revit y el ensayo no coinciden. tolerancia en %."""
    a = dict((p[u'id'], p) for p in calculadas)
    b = dict((p[u'id'], p) for p in medidas)
    sal = []
    for i in sorted(set(a) | set(b)):
        if i not in a or i not in b:
            sal.append(u'%s: solo esta en %s' % (i, u'el ensayo' if i in a else u'Revit'))
            continue
        for m in (u'area_m2', u'volumen_m3'):
            x, y = a[i][m], b[i][m]
            if a[i][u'clase'] in (u'Puerta', u'Ventana'):
                continue
            if abs(x - y) > max(abs(x) * tolerancia / 100.0, .001):
                sal.append(u'%s %s: ensayo %.3f, Revit %.3f' % (i, m, x, y))
    return sal


def guardar(d, piezas, carpeta):
    escribir_csv(os.path.join(carpeta, u'cantidades netas.csv'), CAMPOS, piezas)
    escribir_csv(os.path.join(carpeta, u'cuadro de cantidades.csv'), COLUMNAS, cuadro(d, piezas))
    escribir_csv(os.path.join(carpeta, u'trabajos sin partida.csv'), CAMPOS, [p for p in piezas if p[u'partida'] == SIN])


if __name__ == '__main__':
    aqui = os.path.dirname(os.path.abspath(__file__))
    datos = Datos(os.path.join(aqui, 'datos'))
    errores = revisar(datos)
    if errores:
        print(u'NO CONSTRUIR. Corregir las tablas:')
        for e in errores:
            print(u'- ' + e)
        sys.exit(1)
    destino = os.path.join(aqui, 'ensayo')
    if not os.path.isdir(destino):
        os.makedirs(destino)
    guardar(datos, ensayo(datos), destino)
    print(u'Tablas correctas. Resultado en la carpeta "ensayo".')
    for x in cuadro(datos, ensayo(datos)):
        print(u'%-5s %-34s %8s %-3s %s' % (x[u'partida'], x[u'descripcion'], forma(x[u'final']), x[u'unidad'], x[u'estado']))
