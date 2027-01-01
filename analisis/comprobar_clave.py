"""Comprueba la copia de la clave y cuenta sus entradas.

Uso: python3 -I analisis/comprobar_clave.py . [v1]

Lee transcripcion/clave_<v>.tsv y escribe resultados/recuento_clave_<v>.txt.
Comprueba que cada fila tiene siete campos y que los números van seguidos.
Cuenta las entradas por folio y por grado de duda, y lista las palabras
clave repetidas (un mismo código para dos cosas sería un fallo de la clave
o de la copia).
"""
import collections
import os
import sys

raiz = sys.argv[1] if len(sys.argv) > 1 else '.'
v = sys.argv[2] if len(sys.argv) > 2 else 'v1'
ruta = os.path.join(raiz, 'transcripcion', f'clave_{v}.tsv')

filas = []
with open(ruta, encoding='utf-8') as f:
    for linea in f:
        linea = linea.rstrip('\n')
        if not linea or linea.startswith('#'):
            continue
        filas.append(linea.split('\t'))
cabecera, filas = filas[0], filas[1:]
assert cabecera == ['n', 'folio', 'col', 'en_claro', 'palabra_clave', 'duda', 'nota'], cabecera
assert all(len(r) == 7 for r in filas), 'hay filas sin siete campos'
assert [int(r[0]) for r in filas] == list(range(1, len(filas) + 1)), 'los números no van seguidos'
assert all(r[5] in ('', '?', '??') for r in filas), 'valor de duda desconocido'

salida = []
def di(s=''):
    salida.append(s)
    print(s)

grado = {'': 'sin duda', '?': 'dudosa', '??': 'sin leer'}
di(f'Clave de Velasco, copia {v}: {len(filas)} entradas')
di()
di('Por folio y grado de duda')
di(f'{"folio":^7} | {"sin duda":^9} | {"dudosa":^7} | {"sin leer":^9} | {"total":^6}')
por_folio = collections.OrderedDict()
for r in filas:
    por_folio.setdefault(r[1], collections.Counter())[r[5]] += 1
for fo, c in por_folio.items():
    di(f'{fo:^7} | {c[""]:^9} | {c["?"]:^7} | {c["??"]:^9} | {sum(c.values()):^6}')
tot = collections.Counter(r[5] for r in filas)
di(f'{"total":^7} | {tot[""]:^9} | {tot["?"]:^7} | {tot["??"]:^9} | {len(filas):^6}')
di()

leidas = [r for r in filas if r[5] != '??' and not r[4].startswith('¿') and r[4] not in ('—', '')]
cuenta = collections.Counter(r[4].lower() for r in leidas)
repetidas = {k: n for k, n in cuenta.items() if n > 1}
di(f'Palabras clave leídas (sin contar las que llevan ¿?): {len(leidas)}')
di(f'Palabras clave repetidas: {len(repetidas)}')
for k in sorted(repetidas):
    ns = ', '.join(f'{r[0]} ({r[3]})' for r in leidas if r[4].lower() == k)
    di(f'  {k}: {ns}')
di()

claros = collections.Counter(r[3].lower() for r in filas if '¿' not in r[3] and r[3] != '(tachado)')
dobles = {k: n for k, n in claros.items() if n > 1}
di(f'En claro repetido: {len(dobles)}')
for k in sorted(dobles):
    ns = ', '.join(f'{r[0]} ({r[4]})' for r in filas if r[3].lower() == k)
    di(f'  {k}: {ns}')

os.makedirs(os.path.join(raiz, 'resultados'), exist_ok=True)
with open(os.path.join(raiz, 'resultados', f'recuento_clave_{v}.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(salida) + '\n')
