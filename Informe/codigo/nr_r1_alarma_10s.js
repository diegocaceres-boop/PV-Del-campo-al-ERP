// Regla R1 (bomba): Bombeo.Alarma en true durante 10 s seguidos.
// La suscripcion OPC UA solo avisa cuando el valor cambia: un temporizador cuenta los 10 s
// y se cancela si la alarma vuelve a false antes de tiempo.
if (msg.topic === 'ns=2;s=Bombeo.Presion') { context.set('presion', msg.payload); return null; }
if (msg.topic !== 'ns=2;s=Bombeo.Alarma') { return null; }
let t = context.get('timer');
if (msg.payload === true) {
    if (!t) {
        node.status({fill: 'yellow', shape: 'ring', text: 'alarma: contando 10 s'});
        t = setTimeout(() => {
            context.set('timer', null);
            const bar = Math.round((context.get('presion') || 0) * 1000 / 1023) / 100;
            node.status({fill: 'red', shape: 'dot', text: 'R1 disparada'});
            node.send({ sol: { regla: 'R1', equipo: 'B-101', prioridad: '3',
                motivo: 'Sobrepresión en B-101: alarma 10 s seguidos (' + bar + ' bar)',
                detalle: 'Regla R1. Bombeo.Alarma (OPC UA) en true durante 10 s; presión ' + bar +
                         ' bar (' + context.get('presion') + ' cuentas). Umbral de alarma 818 cuentas (8,0 bar).' } });
        }, 10000);
        context.set('timer', t);
    }
} else {
    if (t) { clearTimeout(t); context.set('timer', null); }
    node.status({fill: 'green', shape: 'dot', text: 'normal'});
}
return null;

// --- pestaña "On Stop" (finalize) del mismo nodo ---
const t = context.get('timer'); if (t) { clearTimeout(t); }
