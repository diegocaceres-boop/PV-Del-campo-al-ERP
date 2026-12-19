# Recortes y composiciones de las evidencias para el informe IEEE del proyecto PV.
# Uso: python figuras_informe.py <carpeta Evidencias> <carpeta Informe/Figures>
# Las capturas originales no se modifican: todo se escribe en <Informe/Figures>.
# Criterio: a la escala con que entra cada figura en el PDF, el texto clave queda en ~6 pt o más.
import sys
from PIL import Image, ImageOps, ImageDraw

EV, OUT = sys.argv[1], sys.argv[2]
GRIS = (140, 140, 140)
NARANJA = (255, 140, 0)


def borde(im):
    return ImageOps.expand(im, border=1, fill=GRIS)


def escala(im, f):
    return im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)


def reloj(im, caja=None, f=1.3, dy=0):
    # Reloj y fecha de la barra de tareas (esquina inferior derecha), ampliado
    w, h = im.size
    caja = caja or (w - 88, 1030 + dy, w, 1075 + dy)
    return borde(escala(im.crop(caja), f))


def lienzo(w, h):
    return Image.new('RGB', (w, h), 'white')


# --- F0_01: indicadores del portal (ampliados) y reloj arriba; escena 3D de los dos tableros debajo
im = Image.open(f'{EV}/F0_01_portal_verde.png').convert('RGB')
ind = borde(escala(im.crop((440, 106, 830, 146)), 1.2))
clk = reloj(im, caja=(im.width - 98, 1030, im.width, 1075))
esc = im.crop((230, 305, 1390, 875))
W = 714
esc = borde(escala(esc, (W - 2) / esc.width))
alto_sup = max(ind.height, clk.height)
o = lienzo(W, alto_sup + 6 + esc.height)
o.paste(ind, (0, (alto_sup - ind.height) // 2))
o.paste(clk, (W - clk.width, 0))
o.paste(esc, (0, alto_sup + 6))
o.save(f'{OUT}/F0_01_portal_indicadores.png'); print('F0_01', o.size)

# --- F0_02: orden docker ps y tabla de contenedores, con el reloj debajo a la derecha
im = Image.open(f'{EV}/F0_02_docker_ps.png').convert('RGB')
tab = borde(im.crop((10, 160, 765, 437)))
clk = reloj(im, caja=(684, 452, 791, 502), f=1.2)
o = lienzo(tab.width, tab.height + 6 + clk.height)
o.paste(tab, (0, 0)); o.paste(clk, (tab.width - clk.width, tab.height + 6))
o.save(f'{OUT}/F0_02_docker_ps_contenedores.png'); print('F0_02', o.size)

# --- F1_01: tablero 2 cableado (ESP32 PLC, cables, switch y potenciómetro); a la derecha, POT T2 y reloj
im = Image.open(f'{EV}/F1_01_3D_tablero2.png').convert('RGB')
esc = borde(im.crop((25, 330, 555, 815)))
pot = borde(escala(im.crop((325, 966, 460, 1001)), 1.4))
clk = reloj(im, f=1.5)
der = max(pot.width, clk.width)
o = lienzo(esc.width + 10 + der, esc.height)
o.paste(esc, (0, 0))
x = esc.width + 10
o.paste(clk, (x + der - clk.width, esc.height - clk.height))
o.paste(pot, (x + der - pot.width, esc.height - clk.height - 8 - pot.height))
o.save(f'{OUT}/F1_01_tablero2_cableado.png'); print('F1_01', o.size)

# --- F1_02: solo las líneas del monitor serie, de «corriendo ...» a la primera «P=439 ...»; reloj a la derecha
im = Image.open(f'{EV}/F1_02_monitor_serie.png').convert('RGB')
mon = borde(im.crop((26, 44, 356, 209)))
clk = reloj(im, caja=(330, 436, 417, 480), f=1.3)
o = lienzo(mon.width + 10 + clk.width, mon.height)
o.paste(mon, (0, 0)); o.paste(clk, (mon.width + 10, mon.height - clk.height))
o.save(f'{OUT}/F1_02_monitor_arranque.png'); print('F1_02', o.size)

# --- Serie de la protección: un panel compuesto por captura, todos con el mismo tamaño y escala.
# Arriba: cuatro líneas del monitor serie (sin el prefijo «Serial:»), con la línea clave recuadrada.
# Abajo: registros [0]-[5] leídos con mbpoll (ampliados x1.25) | foco de REL-B (x1.5) | POT T2 sobre el reloj.
serie = {
    # archivo: (salida, desplazamiento vertical, monitor (y0, y1), línea clave (0-3 o None), registros (y0, y1))
    'F1_03_mbpoll_reposo.png':    ('F1_03_panel_reposo', -4, (902, 976), None, (308, 414)),
    'F1_04_mbpoll_alarma.png':    ('F1_04_panel_sobrepresion', 0, (716, 788), 2, (312, 418)),
    'F1_05_rearme_rechazado.png': ('F1_05_panel_rearme_rechazado', 0, (716, 788), 2, (822, 928)),
    'F1_06_rearme_aceptado.png':  ('F1_06_panel_rearme_aceptado', 0, (734, 806), 2, (822, 928)),
}
for f, (nombre, dy, (m0, m1), clave, (r0, r1)) in serie.items():
    im = Image.open(f'{EV}/{f}').convert('RGB')
    mon = im.crop((100, m0, 600, m1))
    if clave is not None:
        d = ImageDraw.Draw(mon)
        paso = (m1 - m0) / 4
        d.rectangle((0, round(clave * paso), mon.width - 1, round((clave + 1) * paso) - 1), outline=NARANJA, width=2)
    mon = borde(mon)
    reg = borde(escala(im.crop((962, r0, 1105, r1)), 1.25))
    foco = borde(escala(im.crop((340, 365 + dy, 450, 435 + dy)), 1.5))
    pot = borde(escala(im.crop((196, 511 + dy, 330, 546 + dy)), 1.0))
    clk = reloj(im, f=1.2, dy=dy)
    sep = 10
    der = max(pot.width, clk.width)
    ancho_inf = reg.width + sep + foco.width + sep + der
    W = max(mon.width, ancho_inf)
    alto_inf = max(reg.height, foco.height, pot.height + 6 + clk.height)
    o = lienzo(W, mon.height + 8 + alto_inf)
    o.paste(mon, (0, 0))
    y = mon.height + 8
    o.paste(reg, (0, y))
    o.paste(foco, (reg.width + sep, y))
    x = W - der
    o.paste(pot, (x, y)); o.paste(clk, (x, y + pot.height + 6))
    o.save(f'{OUT}/{nombre}.png'); print(nombre, o.size)

# --- F2 (a): árbol del espacio de direcciones con Presion seleccionada y sus atributos (UaExpert, F2_02);
#     el reloj, debajo del árbol
im = Image.open(f'{EV}/F2_02_attributes_presion.png').convert('RGB')
arbol = borde(im.crop((0, 182, 200, 512)))
attr = borde(im.crop((535, 196, 880, 702)))
clk = reloj(im, caja=(im.width - 106, 1030, im.width, 1075), f=1.2)
o = lienzo(arbol.width + 10 + attr.width, attr.height)
o.paste(arbol, (0, 0)); o.paste(clk, (0, attr.height - clk.height)); o.paste(attr, (arbol.width + 10, 0))
o.save(f'{OUT}/F2_02_arbol_atributos_presion.png'); print('F2_02', o.size)

# --- F2 (b): cuatro estados de la pasarela. Cada panel: vista Data Access de UaExpert en dos bloques
#     (Display name..DataType | Server timestamp..StatusCode, sin la columna Source timestamp);
#     debajo, el otro eslabón (dos líneas del monitor serie del PLC o la línea de estado de la pasarela,
#     partida en dos por una coma); abajo, POT T2 y la hora.
FILAS = (145, 300)
f2 = {
    # archivo: (salida, bloques x de la tabla, 'mon' o recortes de la línea JSON (y0, y1, x0, xc, x1), con POT)
    'F2_03_data_access_good.png':    ('F2_03_panel_lectura_good', [(1357, 1576), (1701, 1915)], 'mon', True),
    'F2_04_escritura_rechazada.png': ('F2_04_panel_escritura_rechazada', [(428, 714), (839, 1047)], (166, 189, 1060, 1419, 1893), False),
    'F2_05_escritura_aceptada.png':  ('F2_05_panel_escritura_aceptada', [(1346, 1632), (1759, 1885)], 'mon', True),
    # F2_06 (1:26): estado de la pasarela formateado con json.tool; se recorta de "ok" a "rechazadas"
    'F2_06_estado_pasarela.png':     ('F2_06_panel_estado_seguro', [(428, 645), (771, 985)], ('caja', (1005, 188, 1235, 308)), False),
}
W = 506
paneles = []
for f, (nombre, bloques, abajo, con_pot) in f2.items():
    im = Image.open(f'{EV}/{f}').convert('RGB')
    piezas = [borde(im.crop((x0, FILAS[0], x1, FILAS[1]))) for x0, x1 in bloques]
    tabla = lienzo(sum(p.width for p in piezas) + 6 * (len(piezas) - 1), piezas[0].height)
    x = 0
    for p in piezas:
        tabla.paste(p, (x, 0)); x += p.width + 6
    if abajo == 'mon':
        medio = borde(im.crop((128, 738, 610, 784)))
    elif abajo[0] == 'caja':
        medio = borde(im.crop(abajo[1]))
    else:
        y0, y1, x0, xc, x1 = abajo
        a = im.crop((x0, y0, xc, y1)); b = im.crop((xc + 1, y0, x1, y1))
        m = Image.new('RGB', (max(a.width, b.width) + 8, a.height + b.height), im.getpixel((x0 + 2, y0 + 2)))
        m.paste(a, (4, 0)); m.paste(b, (4, a.height))
        medio = borde(m)
    clk = reloj(im, caja=(im.width - 106, 1030, im.width, 1075), f=1.2)
    pot = borde(im.crop((240, 680, 400, 712))) if con_pot else None
    paneles.append((nombre, tabla, medio, clk, pot))

def alto(t, m, c, p):
    if p is None and m.width + 10 + c.width <= W:
        return t.height + 6 + m.height
    return t.height + 6 + m.height + 6 + max(c.height, p.height if p else 0)

H = max(alto(t, m, c, p) for _, t, m, c, p in paneles)
for nombre, tabla, medio, clk, pot in paneles:
    o = lienzo(W, H)
    o.paste(tabla, (0, 0))
    y2 = tabla.height + 6
    o.paste(medio, (0, y2))
    if pot is None and medio.width + 10 + clk.width <= W:
        o.paste(clk, (W - clk.width, y2 + medio.height - clk.height))
    else:
        y3 = y2 + medio.height + 6
        alto3 = max(clk.height, pot.height if pot else 0)
        if pot:
            o.paste(pot, (0, y3 + (alto3 - pot.height) // 2))
        o.paste(clk, (W - clk.width, y3))
    o.save(f'{OUT}/{nombre}.png'); print(nombre, o.size, tabla.width, medio.size)


# ===================== F3: tanque remoto por LoRaWAN =====================
def reloj_d(im, f=1.2):
    return reloj(im, caja=(im.width - 106, 1030, im.width, 1075), f=f)


def fila(piezas, sep=10, fondo='white'):
    o = lienzo(sum(p.width for p in piezas) + sep * (len(piezas) - 1), max(p.height for p in piezas))
    x = 0
    for p in piezas:
        o.paste(p, (x, o.height - p.height)); x += p.width + sep
    return o


# (a) monitor del Controllino 1 (A0, A1, estado) con POT T1 y la hora; (b) monitor del ESP32 PLC 1 (unión y tramas)
im = Image.open(f'{EV}/F3_01_3D_tablero1.png').convert('RGB')
mon = borde(im.crop((1512, 402, 1822, 447)))
pot = borde(im.crop((812, 945, 1005, 978)))
izq = lienzo(max(mon.width, pot.width), mon.height + 8 + pot.height)
izq.paste(mon, (0, 0)); izq.paste(pot, (0, mon.height + 8))
ctl = fila([izq, reloj_d(im)], sep=20)
im = Image.open(f'{EV}/F3_02_nodo_union.png').convert('RGB')
nodo = fila([borde(im.crop((1432, 456, 1830, 683))), reloj_d(im)], sep=20)
Wn = max(ctl.width, nodo.width)
for img, n in [(ctl, 'F3_01_controllino_monitor'), (nodo, 'F3_02_nodo_union_monitor')]:
    c = lienzo(Wn, img.height); c.paste(img, (0, 0)); c.save(f'{OUT}/{n}.png')

# Web de la pasarela: título, tramas de la unión y primeras subidas (sin la columna «estado»), estado y configuración
im = Image.open(f'{EV}/F3_03_web_pasarela.png').convert('RGB')
tit = borde(im.crop((20, 115, 1010, 148)))
cab = im.crop((483, 224, 1440, 252)); filas = im.crop((483, 646, 1440, 858))
tr = Image.new('RGB', (cab.width, cab.height + filas.height)); tr.paste(cab, (0, 0)); tr.paste(filas, (0, cab.height))
tr = borde(tr)
est = borde(im.crop((30, 185, 448, 432)))
cfg = borde(im.crop((30, 478, 448, 738)))
abajo = fila([est, cfg, reloj_d(im)], sep=10)
W = max(tit.width, tr.width, abajo.width)
o = lienzo(W, tit.height + 8 + tr.height + 8 + abajo.height)
o.paste(tit, (0, 0)); o.paste(tr, (0, tit.height + 8)); o.paste(abajo, (0, tit.height + 8 + tr.height + 8))
o.save(f'{OUT}/F3_03_pasarela_lorawan.png'); print('F3_03', o.size)

# mosquitto_sub: (a) envío normal (fCnt 40); (b) primer envío tras subir POT T1 al 40 % (fCnt 42)
im = Image.open(f'{EV}/F3_04_mosquitto_normal.png').convert('RGB')
def pila(arriba, piezas_abajo, sep=6):
    ab = fila(piezas_abajo, sep=8)
    o = lienzo(max(arriba.width, ab.width), arriba.height + sep + ab.height)
    o.paste(arriba, (0, 0)); o.paste(ab, (o.width - ab.width, arriba.height + sep)); return o


normal = pila(borde(im.crop((8, 728, 445, 888))), [reloj_d(im, f=1.0)])
im = Image.open(f'{EV}/F3_05_mosquitto_alarma.png').convert('RGB')
der = lienzo(200, 0)
alarma = pila(borde(im.crop((968, 247, 1405, 408))), [borde(im.crop((82, 680, 240, 712))), reloj_d(im, f=1.0)])
# mismo ancho de lienzo para que las dos entren a la misma escala
Wm = max(normal.width, alarma.width)
for img, n in [(normal, 'F3_04_mqtt_normal'), (alarma, 'F3_05_mqtt_alarma')]:
    c = lienzo(Wm, img.height); c.paste(img, (0, 0)); c.save(f'{OUT}/{n}.png')

# Autocorrector de la práctica de LoRaWAN: solo el panel de comprobaciones, con la hora
im = Image.open(f'{EV}/F3_06_autocorrector_6de7.png').convert('RGB')
pila(borde(im.crop((1425, 285, 1860, 842))), [reloj_d(im, f=1.0)]).save(f'{OUT}/F3_06_autocorrector_6de7.png')
for n in ['F3_01_controllino_monitor', 'F3_02_nodo_union_monitor', 'F3_04_mqtt_normal', 'F3_05_mqtt_alarma', 'F3_06_autocorrector_6de7']:
    print(n, Image.open(f'{OUT}/{n}.png').size)


# ===================== F4: Node-RED, tablero único y autocorrector =====================
# Tablero único (F4_03): grupos Bombeo y Tanque arriba; debajo, el grupo ERP, POT T1/T2 del portal y la hora.
im = Image.open(f'{EV}/F4_03_tablero_unico.png').convert('RGB')
bt = borde(im.crop((830, 175, 1527, 747)))          # grupos Bombeo y Tanque
erp = borde(im.crop((1541, 175, 1882, 307)))        # grupo ERP
pot = borde(im.crop((205, 676, 525, 712)))          # POT T1 32 / T2 56
clk = reloj_d(im, f=1.3)
der = lienzo(max(pot.width, clk.width), pot.height + 6 + clk.height)
der.paste(pot, (der.width - pot.width, 0)); der.paste(clk, (der.width - clk.width, pot.height + 6))
abajo = lienzo(bt.width, max(erp.height, der.height))
abajo.paste(erp, (0, 0)); abajo.paste(der, (bt.width - der.width, 0))
W = max(bt.width, abajo.width)
o = lienzo(W, bt.height + 8 + abajo.height)
o.paste(bt, (0, 0)); o.paste(abajo, (0, bt.height + 8))
o.save(f'{OUT}/F4_03_tablero_unico.png'); print('F4_03', o.size)

# Autocorrector 7/7 (F4_04): solo la lista de comprobaciones y el total, con la hora
im = Image.open(f'{EV}/F4_04_autocorrector_7de7.png').convert('RGB')
pila(borde(im.crop((1425, 462, 1862, 985))), [reloj_d(im, f=1.0)]).save(f'{OUT}/F4_04_autocorrector_7de7.png')
print('F4_04', Image.open(f'{OUT}/F4_04_autocorrector_7de7.png').size)

# ===================== F5: Odoo y JSON-RPC =====================
# Prueba manual (F5_02): Kanban de Odoo (izquierda) y pestaña «Gestión» con los estados uid = 2 y solicitud id 4 (derecha)
im = Image.open(f'{EV}/F5_02_prueba_manual.png').convert('RGB')
kan = borde(im.crop((18, 240, 700, 602)))
nr = borde(im.crop((1095, 298, 1890, 716)))
clk = reloj_d(im, f=1.2)
# los estados bajo los nodos («uid = 2», «solicitud id 4») son letra pequeña: se repiten ampliados x2 junto a la hora
uid = borde(escala(im.crop((1410, 468, 1482, 490)), 2.0))
sol = borde(escala(im.crop((1500, 694, 1602, 716)), 2.0))
abajo = fila([clk, uid, sol], sep=14)
izq = lienzo(kan.width, kan.height + 8 + abajo.height)
izq.paste(kan, (0, 0)); izq.paste(abajo, (0, kan.height + 8))
o = lienzo(izq.width + 12 + nr.width, max(izq.height, nr.height))
o.paste(izq, (0, 0)); o.paste(nr, (izq.width + 12, 0))
o.save(f'{OUT}/F5_02_prueba_manual.png'); print('F5_02', o.size)

# Ensayo del Paso 30, dos paneles del mismo alto, para una figura a doble columna:
# (a) ronda 2 (F5_05): columna «Nueva solicitud» del Kanban con las dos solicitudes abiertas (x0.8, su letra
#     es mayor) y, a la derecha, los tres avisos de «decidir y crear» en el panel de depuración, con la hora debajo;
# (b) grupo ERP del tablero (F5_09) con la última solicitud publicada en planta/erp/solicitud (x0.75), y la hora.
im = Image.open(f'{EV}/F5_05_ronda2_sin_duplicar.png').convert('RGB')
kan = borde(escala(im.crop((20, 286, 366, 662)), 0.8))
dbg = borde(im.crop((1503, 244, 1826, 488)))
clk = reloj_d(im, f=1.0)
der = lienzo(dbg.width, kan.height)
der.paste(dbg, (0, 0)); der.paste(clk, (der.width - clk.width, der.height - clk.height))
ronda2 = lienzo(kan.width + 10 + der.width, kan.height)
ronda2.paste(kan, (0, 0)); ronda2.paste(der, (kan.width + 10, 0))
ronda2.save(f'{OUT}/F5_05_ronda2_avisos.png'); print('F5_05', ronda2.size)
im = Image.open(f'{EV}/F5_09_tablero_erp.png').convert('RGB')
erp = borde(escala(im.crop((683, 167, 1002, 515)), 0.75))
clk = reloj_d(im, f=1.0)
o = lienzo(erp.width, ronda2.height)
o.paste(erp, (0, 0)); o.paste(clk, (o.width - clk.width, o.height - clk.height))
o.save(f'{OUT}/F5_09_grupo_erp.png'); print('F5_09', o.size)


# ===================== F6: prueba extremo a extremo =====================
AZUL = (31, 111, 178)


def pila_v(piezas, sep=6, alinear='izq'):
    # Apila en vertical, alineando a la izquierda (o a la derecha)
    o = lienzo(max(p.width for p in piezas), sum(p.height for p in piezas) + sep * (len(piezas) - 1))
    y = 0
    for p in piezas:
        o.paste(p, (0 if alinear == 'izq' else o.width - p.width, y)); y += p.height + sep
    return o


def fila_sup(piezas, sep=10):
    # Pone en fila, alineando por arriba
    o = lienzo(sum(p.width for p in piezas) + sep * (len(piezas) - 1), max(p.height for p in piezas))
    x = 0
    for p in piezas:
        o.paste(p, (x, 0)); x += p.width + sep
    return o


def ancho_fijo(img, W):
    c = lienzo(W, img.height); c.paste(img, (0, 0)); return c


def reloj_4k(im, f=1.0):
    # Capturas de doble pantalla (3840 px): reloj de la pantalla izquierda
    return borde(escala(im.crop((1805, 1025, 1915, 1075)), f))


def ua_fila(im, x0, x1, y_hdr=(146, 169), y_fila=(247, 273)):
    # UaExpert, vista Data Access: cabecera y la fila de Presion
    cab = im.crop((x0, y_hdr[0], x1, y_hdr[1])); fil = im.crop((x0, y_fila[0], x1, y_fila[1]))
    o = Image.new('RGB', (cab.width, cab.height + fil.height)); o.paste(cab, (0, 0)); o.paste(fil, (0, cab.height))
    return borde(o)


def vigilante(im, i0, n=6):
    # Ventana de PowerShell que muestra el campo plc del estado de la pasarela: n líneas desde la i0
    return borde(im.crop((1922, 59 + 19 * i0 - 3, 2124, 59 + 19 * (i0 + n - 1) + 16 + 3)))


# --- Recorridos (Pasos 31 y 32): dos paneles para una figura a doble columna (en el informe, con la misma altura)
# (a) Bomba (F6_01): UaExpert (cinco variables) | debajo, grupo Bombeo del tablero y los registros [0]-[9] de mbpoll,
#     con POT T2 y la hora
im = Image.open(f'{EV}/F6_01_camino_bomba.png').convert('RGB')
ua = borde(im.crop((428, 654, 958, 808)))
bom = borde(im.crop((980, 680, 1272, 1010)))
reg = borde(im.crop((968, 304, 1076, 487)))
pot = borde(im.crop((214, 395, 370, 428)))
der = fila_sup([reg, pila_v([pot, reloj_d(im)])], sep=10)
pila_v([ua, fila_sup([bom, der], sep=10)]).save(f'{OUT}/F6_01_recorrido_bomba.png')
# (b) Tanque (F6_02): ChirpStack (Events), POT T1 y la hora | grupo Tanque; debajo, el mismo ascendente en
#     mosquitto_sub (ampliado x1.45: la terminal tiene la letra pequeña)
im = Image.open(f'{EV}/F6_02_camino_tanque.png').convert('RGB')
cs_t = im.crop((1206, 118, 1480, 156)); cs_b = im.crop((1206, 256, 1500, 522))
cs = lienzo(max(cs_t.width, cs_b.width), cs_t.height + cs_b.height); cs.paste(cs_t, (0, 0)); cs.paste(cs_b, (0, cs_t.height))
cs = borde(cs)
mq = borde(escala(im.crop((1925, 873, 2262, 1003)), 1.45))
tq = borde(im.crop((3356, 139, 3580, 551)))
pot = borde(im.crop((36, 462, 214, 497)))
izq = pila_v([cs, fila_sup([pot, reloj_4k(im)], sep=8)])
pila_v([fila_sup([izq, tq], sep=10), mq]).save(f'{OUT}/F6_02_recorrido_tanque.png')
for n in ['F6_01_recorrido_bomba', 'F6_02_recorrido_tanque']:
    print(n, Image.open(f'{OUT}/{n}.png').size)

# --- Cambio simultáneo (F6_03): grupos Bombeo y Tanque con la hora del último dato (x0.78); debajo, cinco líneas
#     del monitor del nodo (muestras antes y después del cambio) y, abajo, POT T1/T2 y la hora
im = Image.open(f'{EV}/F6_03_cambio_simultaneo.png').convert('RGB')
grupos = borde(escala(im.crop((978, 167, 1580, 683)), 0.78))
mon = borde(im.crop((44, 702, 560, 810)))
pot = borde(im.crop((36, 465, 370, 498)))
clk = reloj_d(im, f=1.0)
W = max(grupos.width, mon.width)
abajo = lienzo(W, max(pot.height, clk.height)); abajo.paste(pot, (0, 0)); abajo.paste(clk, (W - clk.width, 0))
pila_v([ancho_fijo(grupos, W), mon, abajo]).save(f'{OUT}/F6_03_cambio_simultaneo.png')
print('F6_03', Image.open(f'{OUT}/F6_03_cambio_simultaneo.png').size)

# --- Fallo provocado (Paso 33): cuatro paneles iguales para una figura a doble columna (2 x 2).
#     Arriba: UaExpert, cabecera y fila de Presion. Debajo, a la izquierda: POT T1/T2; el vigilante del campo plc
#     (seis líneas alrededor del cambio) junto a la hora; y el grupo ERP. A la derecha: el grupo Bombeo del tablero.
W = 562
fallo = {
    # archivo: (salida, x de la tabla de UaExpert, primera línea del vigilante)
    'F6_04_fallo_cable.png':           ('F6_04_panel_cable_quitado', (1345, 1905), 16),
    'F6_05_recuperado.png':            ('F6_05_panel_cable_repuesto', (1345, 1905), 38),
    'F6_04b_indicador_plc.png':        ('F6_04b_panel_indicador_sin_com', (1387, 1918), 34),
    'F6_05b_indicador_recuperado.png': ('F6_05b_panel_indicador_en_linea', (1387, 1918), 23),
}
paneles = []
for f, (nombre, (x0, x1), i0) in fallo.items():
    im = Image.open(f'{EV}/{f}').convert('RGB')
    ua = ua_fila(im, x0, x1)
    pot = borde(im.crop((36, 575, 366, 606)))
    vig = fila_sup([vigilante(im, i0), reloj_4k(im)], sep=10)
    erp = borde(im.crop((3589, 141, 3809, 414)))
    bom = borde(im.crop((3126, 141, 3347, 576)))
    izq = pila_v([pot, vig, erp])
    fila2 = lienzo(W, max(izq.height, bom.height)); fila2.paste(izq, (0, 0)); fila2.paste(bom, (W - bom.width, 0))
    paneles.append((nombre, pila_v([ua, fila2])))
H = max(p.height for _, p in paneles)
for nombre, p in paneles:
    c = lienzo(W, H); c.paste(p, (0, 0)); c.save(f'{OUT}/{nombre}.png'); print(nombre, p.size)

# --- Wireshark (Paso 34): filtro; lista de paquetes (No., Time, Source, Destination, Length e Info, sin la columna
#     Protocol) con la respuesta 7276 seleccionada; debajo, el árbol de la capa Modbus y el volcado hexadecimal, con la
#     cabecera MBAP y el inicio de la PDU recuadrados, y la hora
im = Image.open(f'{EV}/F6_06_wireshark_modbus.png').convert('RGB')
filtro = borde(im.crop((8, 100, 700, 124)))
columnas = [(0, 88), (88, 345), (345, 472), (535, 662), (830, 1299)]
piezas = []
for c0, c1 in columnas:
    cab = im.crop((c0, 140, c1, 160)); fil = im.crop((c0, 240, c1, 400))
    p = Image.new('RGB', (cab.width, cab.height + fil.height)); p.paste(cab, (0, 0)); p.paste(fil, (0, cab.height))
    piezas.append(p)
lista = Image.new('RGB', (sum(p.width for p in piezas), piezas[0].height), (255, 255, 255))
x = 0
for p in piezas:
    lista.paste(p, (x, 0)); x += p.width
lista = borde(lista)
arbol = borde(im.crop((0, 604, 532, 786)))
hexa = im.crop((965, 500, 1462, 615))
d = ImageDraw.Draw(hexa)
d.rectangle((1076 - 965, 579 - 500, 1268 - 965, 597 - 500), outline=NARANJA, width=2)   # MBAP: 49 41 00 00 00 17 01
d.rectangle((1271 - 965, 579 - 500, 1377 - 965, 597 - 500), outline=AZUL, width=2)      # PDU: 03 14 01 ff
hexa = borde(hexa)
clk = reloj_d(im, f=1.0)
der = lienzo(hexa.width, arbol.height); der.paste(hexa, (0, 0)); der.paste(clk, (der.width - clk.width, der.height - clk.height))
abajo = fila_sup([arbol, der], sep=10)
pila_v([filtro, lista, abajo]).save(f'{OUT}/F6_06_wireshark_modbus.png')
print('F6_06', Image.open(f'{OUT}/F6_06_wireshark_modbus.png').size)

# --- Vista general (F6_07): el 3D con los dos tableros cableados, la antena y la pasarela; debajo, ampliados,
#     los indicadores del portal, POT T1/T2, el estado LoRa del panel lateral y la hora
im = Image.open(f'{EV}/F6_07_vista_general.png').convert('RGB')
W = 1000
esc = borde(escala(im.crop((25, 160, 1443, 912)), (W - 2) / 1418))
ind = borde(escala(im.crop((404, 110, 740, 137)), 1.5))
pot = borde(escala(im.crop((733, 948, 1058, 986)), 1.4))
lora = borde(escala(im.crop((1473, 238, 1852, 280)), 1.75))
clk = reloj_d(im, f=1.6)
f1 = lienzo(W, max(ind.height, pot.height)); f1.paste(ind, (0, 0)); f1.paste(pot, (W - pot.width, 0))
f2 = lienzo(W, max(lora.height, clk.height)); f2.paste(lora, (0, 0)); f2.paste(clk, (W - clk.width, 0))
pila_v([esc, f1, f2], sep=8).save(f'{OUT}/F6_07_vista_general.png')
print('F6_07', Image.open(f'{OUT}/F6_07_vista_general.png').size)
