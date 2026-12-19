// Paso 28: antes de crear, contar solicitudes ABIERTAS de ese equipo
// (equipo = el de la regla y etapa que no es de cierre: stage_id.done = false).
const o = flow.get('odoo'), uid = flow.get('uid'), eq = flow.get('equipos') || {};
const s = msg.sol, id = eq[s.equipo];
if (!uid || !id) { node.warn('Falta el login o el ID de ' + s.equipo); return null; }
// Candado: si ya hay una consulta en curso para este equipo, se ignora este disparo.
if (flow.get('ocupado_' + s.equipo)) { return null; }
flow.set('ocupado_' + s.equipo, true);
s.equipment_id = id;
msg.payload = { jsonrpc: '2.0', method: 'call', id: 4,
    params: { service: 'object', method: 'execute_kw',
        args: [o.db, uid, o.pass, 'maintenance.request', 'search_count',
               [[['equipment_id', '=', id], ['stage_id.done', '=', false]]]] } };
return msg;
