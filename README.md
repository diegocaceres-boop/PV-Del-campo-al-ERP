# Proyecto PV · Del campo al ERP en el banco virtual DEET

**Autor:** Diego Armando Cáceres Lamar · Maestría en Ciencias de la Ingeniería Eléctrica, Universidad de Cuenca · Informática Industrial, diciembre de 2026.

Una planta de agua con dos caminos de datos que terminan en un ERP:

- **Camino de control (cable), tablero 2.** La bomba **B-101**: un ESP32 PLC mide la presión de impulsión, protege la bomba y sirve sus registros por **Modbus TCP**. Una pasarela los publica en **OPC UA** con nombre y apellido.
- **Camino de monitoreo (radio), tablero 1.** El tanque remoto **TR-01**: un nodo **LoRaWAN** de clase A envía temperatura, nivel y alarmas cada 21 s. Pasa por la pasarela de radio, **ChirpStack** y **MQTT**.
- **Node-RED** une los dos caminos. Su pestaña «Supervisión» muestra un tablero único; su pestaña «Gestión» aplica dos reglas de alarma y crea **solicitudes de mantenimiento correctivo en Odoo 17** por JSON-RPC, sin duplicarlas.

Todo corre en el **banco virtual 3D del DEET** ([Practicas-Banco-Deet](https://github.com/jeanaucapina/Practicas-Banco-Deet)), en contenedores Docker del propio computador.

## Qué hay en el repositorio

| Carpeta | Contenido |
|---|---|
| `Informe/` | Informe en formato IEEE: `PV_Caceres_Lamar.pdf` |
| `Codigo/` | Programas de los equipos (ver la tabla de réplica) y el decodificador de ChirpStack |
| `Config/` | Los dos archivos del banco que se modificaron para la pasarela OPC UA (`modelo.json` y `docker-compose_L13.yml`) y el proyecto de UaExpert `PV_UaExpert.uap` (conexión anónima, sin claves) con las cinco variables de `Bombeo` ya en el Data Access View |
| `NodeRED/` | Los dos flujos finales, exportados de Node-RED: `flujo_supervision.json` (pestaña «Supervisión», 55 nodos) y `flujo_gestion.json` (pestaña «Gestión», 37 nodos). Cada uno reúne todos los pasos de la guía |
| `Evidencias/` | Capturas fechadas de cada fase (F0 a F6) y la captura de red `F6_06_modbus.pcapng`. En `Evidencias/Dossier_de_evidencias/`, el dossier `PV_Evidencias.pdf`: qué demuestra cada captura, con el dato clave ampliado y su fecha, la trazabilidad de cada entregable a sus capturas y al informe, y el mapa del sistema con las capturas de cada pieza |
| `Observaciones/` | Validación del banco virtual en dos momentos, con incidencias, observaciones y propuestas de mejora: `Observaciones_Banco_PV_DiegoCaceres.pdf` (proyecto final, diciembre de 2026) y `L10/Observaciones_Banco_L10_DiegoCaceres.pdf` (Práctica L10, noviembre de 2026). Varias propuestas del documento de la L10 ya están atendidas en la versión del banco usada en el proyecto |

## Requisitos

- Windows 10 22H2 u 11 de 64 bits con **Docker Desktop** (motor WSL 2).
- El banco virtual DEET clonado y funcionando. Portal en `http://localhost:8090/lab`.
- **UaExpert**, como cliente OPC UA de prueba.
- Wireshark se abre desde el propio portal («4 · Analizar el tráfico»).

## Direcciones del sistema (red `tab_lan`, 192.168.1.0/24)

| Elemento | Contenedor · IP | Desde el PC |
|---|---|---|
| PLC de bombeo (ESP32 PLC, tablero 2) | `tab2-esp32plc` · .20:502 | — |
| Pasarela Modbus ↔ OPC UA | `l13-opcua` · .64:4841 | `opc.tcp://localhost:4841/banco/` |
| Broker MQTT | `tab-broker` · .50:1883 | — (no se publica) |
| Pasarela LoRaWAN (emulada) | `tab-lora` · .70 (UDP 1700) | — |
| ChirpStack y gateway-bridge | `l10-chirpstack` · .81 · `l10-gateway-bridge` · .80 | `http://localhost:8089` |
| Node-RED | `tab-nodered` · .60:1880 | `http://localhost:1890` (tablero en `/dashboard/planta`) |
| Odoo 17 | `l11-odoo` · .63:8069 | `http://localhost:8069` (base `banco`) |

El nodo LoRaWAN y el Controllino del tablero 1 no tienen IP de planta: hablan por el bus RS-485 y por radio.

## Cómo replicarlo

Los resultados y el porqué de cada decisión están en `Informe/PV_Caceres_Lamar.pdf`. Este es el orden de réplica:

1. **Fase 0 · Entorno.** En el portal, preparar en este orden L13 (pasarela OPC UA), L11 (Odoo) y L10 (LoRaWAN). La L10 va la última y después no se vuelve a pulsar «Preparar», porque devuelve los PLC a fábrica y borra el cableado.
2. **Fase 1 · PLC de bombeo.**
   - Cablear el tablero 2 en el 3D: potenciómetro de presión en I0.7, REL-A como marcha de la bomba, REL-B con el foco de 24 V como baliza y el Ethernet al switch.
   - Cargar `Codigo/esp32plc_bombeo_tcp/esp32plc_bombeo_tcp.ino` en el ESP32 PLC del tablero 2, desde «2 · Programarlo» del portal.
   - Probar con `mbpoll -m tcp -a 1 -t 4 -0 -r 0 -c 10 -1 192.168.1.20`.
3. **Fase 2 · OPC UA.** Copiar `Config/modelo.json` y `Config/docker-compose_L13.yml` (este último como `docker-compose.yml`) a `tablero/run/pc/L13/` del banco. Después, `docker restart l13-opcua` y comprobar en UaExpert los nodos `ns=2;s=Bombeo.{Remote,Presion,BombaMarcha,Bomba,Alarma}`.
   - Frente a los archivos de fábrica, cambian dos cosas: `OPCUA_PLC` apunta a `192.168.1.20:502` en lugar de `.10`, y el modelo define las cinco variables de la bomba con NodeId de texto.
   - Para no armar la vista a mano: en UaExpert, **File → Open Project** y elegir `Config/PV_UaExpert.uap`. Se conecta a `opc.tcp://localhost:4841/banco/`, el puerto que el PC publica de la pasarela 192.168.1.64:4841, y muestra las cinco variables con muestreo de 500 ms.
4. **Fase 3 · LoRaWAN.**
   - En el tablero 1: antena primero, P1 en A0 y puente en A1.
   - Cargar `Codigo/controllino_esclavo_tanque/` en el Controllino 1 y `Codigo/esp32plc_nodo_tanque/` en el ESP32 PLC 1, con `JOIN_EUI` y `APP_KEY` **de tu dispositivo**. En el repositorio están en ceros: nunca subas las tuyas.
   - En ChirpStack, crear la pasarela, el perfil `us915_1` con `Codigo/decodificador.js`, la aplicación y el dispositivo.
5. **Fase 4 · Node-RED.**
   - Instalar desde la paleta `node-red-contrib-opcua`. El Dashboard 2.0 ya viene en la imagen del banco.
   - Importar `NodeRED/flujo_supervision.json` (Ctrl+I) y hacer Deploy.
   - Tablero: `http://localhost:1890/dashboard/planta`.
6. **Fase 5 · Odoo.**
   - En Mantenimiento → Equipos, crear `B-101 Bomba de impulsión` y `TR-01 Tanque de reserva`.
   - Importar `NodeRED/flujo_gestion.json`. En la función **«preparar login»**, cambiar `CAMBIAR_CLAVE` por la contraseña del Odoo local (ver «Seguridad»).
   - Hacer Deploy y comprobar en la pestaña «Gestión» que se lee «uid = 2» y «B-101 = 1, TR-01 = 3».
7. **Fase 6 · Prueba extremo a extremo.**
   - Recorrido de cada dato.
   - Fallo provocado: quitar el cable del PLC; el indicador «PLC (vía pasarela)» avisa.
   - Captura Modbus TCP con Wireshark.
   - Pirámide CIM.

Al terminar, se paran los contenedores de Odoo y de la pasarela con `stop`, **nunca** con `down -v`, que borra la base de datos.

## Seguridad

- **Sin claves de LoRaWAN.** `APP_KEY` y `JOIN_EUI` van en ceros; cada uno usa las de su dispositivo.
- **Sin contraseñas en los flujos.** La clave del Odoo se reemplazó por el marcador `CAMBIAR_CLAVE`.
  - En el banco, el Odoo local de prueba usa la credencial de fábrica que indica la guía de la asignatura, y solo vale dentro de ese entorno de prueba.
  - En producción se usaría un usuario técnico con permisos mínimos, solo sobre Mantenimiento, y la credencial iría fuera del flujo: variable de entorno o almacén de credenciales.
- **Sin certificados.** No se sube la carpeta `pki/` de la pasarela OPC UA: la pasarela la genera sola al arrancar.
- `Evidencias/F6_06_modbus.pcapng` contiene solo el tráfico Modbus TCP entre la pasarela y el PLC: se exportaron solo los paquetes mostrados por el filtro. La captura completa de la LAN incluiría el JSON-RPC a Odoo con la credencial en claro.

## Observación sobre la pasarela OPC UA del banco

Cuando la pasarela pierde el PLC, solo marca `plc = false` en su estado HTTP (`.64:8096/api/estado`). Los nodos OPC UA conservan el último valor con calidad **Good**, de modo que UaExpert y el tablero no distinguen un dato viejo de uno estable.

Este proyecto lo resuelve en su propia capa, con el indicador «PLC (vía pasarela)» de Node-RED (en `NodeRED/flujo_supervision.json`). Se sugiere a los autores del banco publicar `BadNoCommunication` (o `UncertainLastUsableValue`) en los nodos mientras dure la pérdida. El caso completo, con las capturas y el fragmento de código, es la incidencia I1 de `Observaciones/Observaciones_Banco_PV_DiegoCaceres.pdf`.
