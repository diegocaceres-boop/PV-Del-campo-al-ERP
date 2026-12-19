// Paso 28: si hay alguna abierta, no se crea. Si no, se arma el create.
const r = msg.payload, s = msg.sol;
if (r.error) { flow.set('ocupado_' + s.equipo, false); node.error('Odoo: ' + JSON.stringify(r.error), msg); return null; }
if (r.result > 0) {
    flow.set('ocupado_' + s.equipo, false);
    node.status({fill: 'grey', shape: 'ring', text: s.equipo + ': ya hay ' + r.result + ' abierta, no se crea (' + new Date().toLocaleTimeString('es-EC', {timeZone: 'America/Guayaquil', hourCycle: 'h23'}) + ')'});
    node.warn(s.equipo + ': ya hay ' + r.result + ' abierta, no se crea');
    return null;
}
const o = flow.get('odoo'), uid = flow.get('uid');
msg.payload = { jsonrpc: '2.0', method: 'call', id: 5,
    params: { service: 'object', method: 'execute_kw',
        args: [o.db, uid, o.pass, 'maintenance.request', 'create', [{
            name: s.motivo, equipment_id: s.equipment_id, maintenance_type: 'corrective',
            priority: s.prioridad, description: s.detalle }]] } };
return msg;
