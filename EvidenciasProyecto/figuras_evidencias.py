# Figuras del dossier de evidencias del proyecto PV.
# Uso: python -I figuras_evidencias.py <carpeta Evidencias> <carpeta Informe/Figures> <carpeta figuras>
# Las capturas originales no se modifican: todo se escribe en <figuras>.
#  - mini_<ID>.jpg : la captura completa, reducida, para ver el contexto.
#  - zoom_<ID>.png : el dato clave ampliado («Dónde mirar»). Si el informe ya tiene un recorte de esa
#    captura, se reutiliza tal cual; si no, se recorta aquí, con el dato recuadrado en naranja y la hora.
import sys
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

EV, INF, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
GRIS = (140, 140, 140)
NARANJA = (255, 140, 0)


def borde(im):
    return ImageOps.expand(im, border=1, fill=GRIS)


def escala(im, f):
    return im if f == 1 else im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)


def lienzo(w, h):
    return Image.new('RGB', (w, h), 'white')


def pieza(im, caja, f=1.0, marcas=()):
    # Recorte de la captura con los datos clave recuadrados (coordenadas de la captura original)
    x0, y0, _, _ = caja
    p = im.crop(caja)
    d = ImageDraw.Draw(p)
    for a, b, c, e in marcas:
        d.rectangle((a - x0 - 2, b - y0 - 2, c - x0 + 2, e - y0 + 2), outline=NARANJA, width=3)
    return borde(escala(p, f))


def reloj(im, f=1.2):
    w = im.width
    return borde(escala(im.crop((w - 106, 1030, w, 1075)), f))


def fila(piezas, sep=10):
    o = lienzo(sum(p.width for p in piezas) + sep * (len(piezas) - 1), max(p.height for p in piezas))
    x = 0
    for p in piezas:
        o.paste(p, (x, 0)); x += p.width + sep
    return o


def pila(piezas, sep=8):
    o = lienzo(max(p.width for p in piezas), sum(p.height for p in piezas) + sep * (len(piezas) - 1))
    y = 0
    for p in piezas:
        o.paste(p, (0, y)); y += p.height + sep
    return o


def abajo_der(img, extra, sep=8):
    # Pone «extra» (normalmente la hora) debajo de img, alineado a la derecha
    o = lienzo(max(img.width, extra.width), img.height + sep + extra.height)
    o.paste(img, (0, 0)); o.paste(extra, (o.width - extra.width, img.height + sep))
    return o


# ---------- Miniaturas de las 47 capturas ----------
for f in sorted(EV.glob('F*.png')):
    im = Image.open(f).convert('RGB')
    ancho = 1600 if im.width > 3000 else min(im.width, 1000)
    escala(im, ancho / im.width).save(OUT / f'mini_{f.stem[:6].rstrip("_")}.jpg', quality=85)

# ---------- Recortes del informe que se reutilizan ----------
del_informe = {
    'F0_01': 'F0_01_portal_indicadores', 'F0_02': 'F0_02_docker_ps_contenedores',
    'F1_01': 'F1_01_tablero2_cableado', 'F1_02': 'F1_02_monitor_arranque',
    'F1_03': 'F1_03_panel_reposo', 'F1_04': 'F1_04_panel_sobrepresion',
    'F1_05': 'F1_05_panel_rearme_rechazado', 'F1_06': 'F1_06_panel_rearme_aceptado',
    'F2_02': 'F2_02_arbol_atributos_presion', 'F2_03': 'F2_03_panel_lectura_good',
    'F2_04': 'F2_04_panel_escritura_rechazada', 'F2_05': 'F2_05_panel_escritura_aceptada',
    'F2_06': 'F2_06_panel_estado_seguro', 'F3_01': 'F3_01_controllino_monitor',
    'F3_02': 'F3_02_nodo_union_monitor', 'F3_03': 'F3_03_pasarela_lorawan',
    'F3_04': 'F3_04_mqtt_normal', 'F3_05': 'F3_05_mqtt_alarma', 'F3_06': 'F3_06_autocorrector_6de7',
    'F4_03': 'F4_03_tablero_unico', 'F4_04': 'F4_04_autocorrector_7de7',
    'F5_02': 'F5_02_prueba_manual', 'F5_05': 'F5_05_ronda2_avisos', 'F5_09': 'F5_09_grupo_erp',
    'F6_01': 'F6_01_recorrido_bomba', 'F6_02': 'F6_02_recorrido_tanque',
    'F6_03': 'F6_03_cambio_simultaneo', 'F6_04': 'F6_04_panel_cable_quitado',
    'F6_04b': 'F6_04b_panel_indicador_sin_com', 'F6_05': 'F6_05_panel_cable_repuesto',
    'F6_05b': 'F6_05b_panel_indicador_en_linea', 'F6_06': 'F6_06_wireshark_modbus',
    'F6_07': 'F6_07_vista_general',
}
for ident, nombre in del_informe.items():
    Image.open(INF / f'{nombre}.png').convert('RGB').save(OUT / f'zoom_{ident}.png')


# ---------- Recortes nuevos (capturas que el informe no muestra) ----------
def abrir(nombre):
    return Image.open(EV / nombre).convert('RGB')


def guardar(ident, img):
    img.save(OUT / f'zoom_{ident}.png'); print(ident, img.size)


# F2_01: árbol de UaExpert con el objeto Bombeo y sus cinco variables
im = abrir('F2_01_uaexpert_arbol.png')
arbol = pieza(im, (0, 182, 300, 515), 1.3, [(52, 266, 200, 428)])
log = pieza(im, (0, 990, 500, 1012), 1.0, [(380, 992, 495, 1010)])
guardar('F2_01', abajo_der(pila([arbol, log]), reloj(im)))

# F3_07: LoRaWAN frames de ChirpStack, la subida de las 23:52:21 desplegada
im = abrir('F3_07_chirpstack_dispositivo.png')
cab = pieza(im, (1285, 115, 1700, 150))
fhdr = pieza(im, (1285, 410, 1700, 632), 1.0, [(1335, 432, 1405, 450), (1325, 608, 1570, 628)])
tx = pieza(im, (1285, 880, 1700, 1002), 1.0, [(1312, 882, 1462, 900), (1335, 980, 1465, 1000)])
guardar('F3_07', abajo_der(pila([cab, fhdr, tx]), reloj(im)))

# F3_08: Events de ChirpStack, el «up» de las 01:46:02 con el objeto decodificado
im = abrir('F3_08_chirpstack_events.png')
cab = pieza(im, (1135, 125, 1430, 157))
ev = pieza(im, (1135, 420, 1640, 886), 1.0, [(1150, 592, 1245, 637), (1135, 714, 1460, 884)])
guardar('F3_08', abajo_der(pila([cab, ev]), reloj(im)))

# F3_09: Gateways de ChirpStack, la pasarela en línea
im = abrir('F3_09_chirpstack_gateways.png')
tabla = pieza(im, (410, 370, 1885, 515), 1.0,
              [(465, 458, 545, 482), (625, 458, 790, 482), (868, 458, 1010, 482), (1245, 458, 1318, 482)])
guardar('F3_09', abajo_der(tabla, reloj(im)))

# F3_10: perfil us915-fsb2-banco, códec en JavaScript con decodeUplink
im = abrir('F3_10_chirpstack_codec.png')
nom = pieza(im, (428, 182, 640, 218))
sel = pieza(im, (440, 375, 1000, 458), 1.0, [(447, 420, 612, 450)])
cod = pieza(im, (442, 522, 1230, 870), 1.0, [(505, 577, 760, 593), (505, 733, 1065, 838)])
guardar('F3_10', abajo_der(pila([nom, sel, cod]), reloj(im)))

# F4_01: paleta de Node-RED, con el nodo OPC UA y el Dashboard 2.0
im = abrir('F4_01_paletas.png')
pal = pieza(im, (790, 365, 1510, 890), 1.0, [(805, 368, 1085, 412), (805, 692, 1030, 736)])
guardar('F4_01', abajo_der(pal, reloj(im)))

# F4_02: pestaña «Supervision» con los dos caminos
im = abrir('F4_02_flujo_supervision.png')
flujo = pieza(im, (315, 295, 1500, 725), 1.0,
              [(826, 428, 1035, 495), (340, 638, 572, 692), (1342, 412, 1480, 466), (950, 615, 1200, 668)])
guardar('F4_02', abajo_der(flujo, reloj(im)))

# F4_05: la parte del Paso 22 (tablero) en la pestaña «Supervision»
im = abrir('F4_05_flujo_tablero.png')
flujo = pieza(im, (315, 222, 1375, 920), 1.0,
              [(320, 225, 906, 260), (320, 528, 502, 563), (320, 866, 525, 918)])
guardar('F4_05', abajo_der(flujo, reloj(im)))

# F5_01: los dos equipos en Odoo
im = abrir('F5_01_equipos.png')
eq = pieza(im, (30, 200, 1890, 448), 0.75, [(36, 321, 944, 443), (976, 321, 1884, 443)])
guardar('F5_01', abajo_der(eq, reloj(im)))

# F5_03: Kanban antes del ensayo, con las columnas y sus contadores
im = abrir('F5_03_kanban_antes.png')
kan = pieza(im, (15, 248, 1760, 500), 0.75, [(20, 252, 432, 310), (460, 252, 872, 310), (900, 252, 1312, 310)])
guardar('F5_03', abajo_der(kan, reloj(im)))

# F5_04: ronda 1, las dos solicitudes nuevas y la 7 publicada por Node-RED
im = abrir('F5_04_ronda1.png')
kan = pieza(im, (20, 290, 365, 660), 1.0, [(25, 355, 360, 657)])
r1 = pieza(im, (988, 372, 1195, 422), 1.3, [(996, 404, 1088, 420)])
r2 = pieza(im, (1095, 575, 1275, 625), 1.3, [(1106, 606, 1262, 622)])
dbg = pieza(im, (1505, 718, 1890, 828), 1.0, [(1512, 768, 1885, 790)])
guardar('F5_04', fila([kan, abajo_der(pila([r1, r2, dbg]), reloj(im))]))

# F5_06: ronda 3, las solicitudes 11 y 12 y los rechazos posteriores
im = abrir('F5_06_ronda3_tras_cierre.png')
kan = pieza(im, (20, 290, 790, 662), 0.75, [(25, 290, 362, 345), (445, 290, 785, 345)])
dbg = pieza(im, (1505, 245, 1905, 640), 1.0,
            [(1512, 296, 1900, 316), (1512, 415, 1900, 435), (1512, 533, 1820, 553), (1512, 614, 1820, 634)])
guardar('F5_06', fila([kan, abajo_der(dbg, reloj(im))]))

# F5_07: ficha de la solicitud 11
im = abrir('F5_07_ficha_solicitud.png')
url = pieza(im, (130, 62, 1010, 88), 0.85, [(291, 64, 343, 86)])
ficha = pieza(im, (25, 240, 1880, 775), 0.6,
              [(55, 350, 915, 398), (55, 420, 482, 448), (260, 559, 372, 585), (968, 608, 1240, 642),
               (1355, 242, 1512, 282), (55, 740, 1060, 768)])
guardar('F5_07', abajo_der(pila([url, ficha]), reloj(im)))

# F5_08: pestaña «Gestión» completa
im = abrir('F5_08_flujo_gestion.png')
ges = pieza(im, (95, 270, 1830, 845), 0.75,
            [(380, 430, 446, 450), (1630, 492, 1800, 540), (1390, 532, 1560, 566), (1630, 745, 1820, 795)])
guardar('F5_08', abajo_der(ges, reloj(im)))
