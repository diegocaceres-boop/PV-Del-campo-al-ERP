// Estado del enlace pasarela-PLC: la pasarela del banco no lo refleja en el StatusCode
// de OPC UA (sigue en Good con el ultimo valor), pero si en su estado HTTP.
const p = msg.payload;
let texto;
if (p && typeof p === 'object' && typeof p.plc === 'boolean') {
    texto = p.plc ? 'EN LÍNEA' : '⚠ SIN COMUNICACIÓN';
} else {
    texto = '⚠ PASARELA SIN RESPUESTA';      // timeout o error de red: payload es texto
}
if (texto === context.get('ultimo')) { return null; }   // solo avisa cuando cambia
context.set('ultimo', texto);
const hora = new Date().toLocaleTimeString('es-EC', {timeZone: 'America/Guayaquil', hourCycle: 'h23'});
node.status({fill: texto === 'EN LÍNEA' ? 'green' : 'red', shape: 'dot', text: texto + ' desde ' + hora});
return { payload: texto + ' desde ' + hora };
