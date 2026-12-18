const assert = require('node:assert/strict');
const fs = require('node:fs');
for (const type of ['nowcasting', 'avertizare_meteo']) {
  const file = fs.readFileSync(__dirname + '/../examples/lovelace_card_' + type + '.yaml','utf8');
  const render = new Function('states', file.slice(file.lastIndexOf('[[[')+3, file.lastIndexOf(']]]')));
  const id = 'binary_sensor.cod_galben_galati_' + (type === 'nowcasting' ? 'nowcasting_activ' : 'avertizare_activa');
  for (const [level, color] of Object.entries({galben:'#ffde07', portocaliu:'#f09035', rosu:'#ea3323'})) {
    for (const [localitate, mention] of [['Ștefănești','Ştefăneşti'], ['Valea Mărului','Valea Marului']]) {
      for (const sep of [' ;',':']) {
        const zona = 'Județul Galaţi' + sep + ' ' + mention + ', Galați, Galații Bistriței';
        const w = {level, zona, mesaj: zona, fenomene:'ceață'};
        const html = render({[id]:{state:'on', attributes:{judet_nume:'Galați',localitate,warnings:[w]}}});
        for (const name of [mention,'Galați']) assert.ok(html.includes('color:'+color+';font-weight:800;">'+name+'</b>'));
        assert.ok(html.includes('Galații Bistriței'));
      }
    }
  }
}
console.log('Cards OK');
