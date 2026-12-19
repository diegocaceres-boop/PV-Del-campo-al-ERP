// Proyecto PV - PLC de bombeo EB-01 (bomba B-101).
// ESP32 PLC 14 del tablero 2 como servidor Modbus TCP en 192.168.1.20:502 (unidad 1),
// con proteccion local por sobrepresion: histeresis y enclavamiento.
//
// Mapa de registros holding (base 0). Sirve los diez registros 0-9 en una sola
// peticion FC3, porque la pasarela Modbus-OPC UA los lee juntos:
//   [0] presion de impulsion: I0.7 (ADC de 12 bits, 0-4095) escalada a 0-1023 cuentas = 0-10,0 bar
//   [1] bomba realmente en marcha: realimentacion del actuador REL-A (1 = marcha)
//   [4] orden de la bomba B-101, escrita por el cliente (1 = marcha)
//   [5] alarma de sobrepresion enclavada (1), baliza en REL-B; se rearma escribiendo 0
//   [2], [3] y [6]-[9] quedan en 0
//
// Proteccion: con la bomba en marcha, si [0] llega a 818 cuentas (8,0 bar), el PLC para
// la bomba y enclava la alarma. Solo se rearma escribiendo 0 en [5] y si la presion ya
// bajo de 716 cuentas (7,0 bar). Corre en cada vuelta de loop(), haya o no cliente.
// Autor: Diego Caceres
#include <ModbusEthernet.h>

uint8_t mac[] = {0xDE, 0xAD, 0xBE, 0xEF, 0x00, 0x20};   // MAC distinta de la del tablero 1
IPAddress ip(192, 168, 1, 20);

const uint16_t N_REGS    = 10;
const uint16_t P_ALM     = 818;   // 8,0 bar: dispara la proteccion
const uint16_t P_REARME  = 716;   // 7,0 bar: por debajo se permite rearmar

ModbusEthernet mb;
bool marcha = false;              // estado real del actuador (REL-A)
bool alarma = false;              // alarma de sobrepresion enclavada (REL-B)

void setup() {
  Serial.begin(115200);
  pinMode(REL_A, OUTPUT);  digitalWrite(REL_A, LOW);
  pinMode(REL_B, OUTPUT);  digitalWrite(REL_B, LOW);

  Ethernet.begin(mac, ip);
  mb.server();                    // escucha en el puerto 502
  mb.addHreg(0, 0, N_REGS);       // registros 0-9, todos en 0
  Serial.print("Servidor Modbus TCP en ");
  Serial.println(Ethernet.localIP());
}

void loop() {
  mb.task();                      // atiende las peticiones de los clientes

  // 1) Lectura de campo: presion escalada de 12 a 10 bits
  uint16_t p = (uint32_t)analogRead(I0_7) * 1023UL / 4095UL;
  mb.Hreg(0, p);

  // 2) Rearme: el cliente escribio 0 en [5] con la alarma enclavada
  if (alarma && mb.Hreg(5) == 0) {
    if (p < P_REARME) {
      alarma = false;
      Serial.println("Alarma rearmada");
    } else {
      Serial.println("Rearme rechazado: la presion sigue alta");
    }
  }

  // 3) Proteccion local por sobrepresion (solo con la bomba en marcha)
  bool orden = mb.Hreg(4) != 0;
  if (marcha && p >= P_ALM && !alarma) {
    alarma = true;
    Serial.printf("SOBREPRESION: %u cuentas >= %u -> bomba parada y alarma enclavada\n", p, P_ALM);
  }
  if (alarma) orden = false;      // con la alarma enclavada la bomba no puede arrancar

  // 4) Actuadores y registros de estado
  marcha = orden;
  digitalWrite(REL_A, marcha ? HIGH : LOW);
  digitalWrite(REL_B, alarma ? HIGH : LOW);
  mb.Hreg(1, marcha ? 1 : 0);
  mb.Hreg(4, orden ? 1 : 0);      // si la proteccion actuo, la orden vuelve a 0
  mb.Hreg(5, alarma ? 1 : 0);

  // 5) Monitor serie cada 2 s
  static unsigned long t_print = 0;
  if (millis() - t_print >= 2000) {
    t_print = millis();
    Serial.printf("P=%u cuentas (%.1f bar)  orden=%u  marcha=%u  alarma=%u\n",
                  p, p * 10.0 / 1023.0, orden, marcha, alarma);
  }
  delay(5);
}
