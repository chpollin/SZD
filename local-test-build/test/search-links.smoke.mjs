import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';
import { JSDOM } from 'jsdom';
import { buildDir } from './paths.mjs';

// The result page of the person search against the hit list it was built from: every hit is shown
// once under its collection and links its own entry, and each filter button shows its collection
// alone. The hit list holds objects of the holdings, of the biography, of the indexes and of the
// theme pages. The full-text page, whose hits are few, is the subject of search-results.smoke.mjs.
const page = 'szd-Suche';
// collection of the hit -> id of its block, the target of the filter button
const blocks = {
  'o:szd.autographen': 'autographen_search', 'o:szd.bibliothek': 'bibliothek_search', 'o:szd.lebensdokumente': 'lebensdokumente_search',
  'o:szd.werke': 'werke_search', 'o:szd.korrespondenzen': 'Korrespondenz_search', 'o:szd.aufsatzablage': 'essay_search',
  'o:szd.lebenskalender': 'biography_search', 'o:szd.personen': 'person_search', 'o:szd.organisation': 'organisation_search', 'o:szd.thema': 'thema_search'
};
const rows = [...readFileSync(resolve(buildDir, page + '.input.xml'), 'utf8').matchAll(/<result>([\s\S]*?)<\/result>/g)].map((m) => m[1]);
// a person or organisation without a name gets no entry
const uris = [...new Set(rows.filter((row) => !/o:szd\.(personen|organisation)#/.test(row.match(/<re uri="([^"]+)"/)[1]) || /<s>[^<]/.test(row))
  .map((row) => row.match(/<re uri="([^"]+)"/)[1]))];
const hits = uris.map((uri) => {
  const [pid, id = ''] = uri.replace('https://gams.uni-graz.at/', '').split('#');
  const block = blocks[pid.replace(/^(o:szd\.thema)\..*/, '$1')];
  assert.ok(block, 'the test knows no block for ' + uri);
  return { uri, pid, id, block };
});
assert.ok(hits.some((hit) => hit.block === 'bibliothek_search') && hits.length > 15, 'the fixture lost its library hits');

for (const locale of ['de', 'en']) {
  const file = page + (locale === 'en' ? '.en' : '') + '.html';
  const { window } = new JSDOM(readFileSync(resolve(buildDir, file), 'utf8'), { runScripts: 'outside-only' });
  const { document } = window;
  assert.equal(document.getElementById('query_result').textContent.trim(), String(hits.length), file + ': hit count');
  const container = document.getElementById('all_search');
  for (const { uri, pid, id, block } of hits) {
    const box = document.getElementById(block);
    assert.ok(box && container.contains(box), `${file} ${uri}: no block ${block}`);
    const entry = '/' + pid + '/sdef:TEI/get?locale=' + locale + (id ? '#' + id : '');
    const links = [...box.querySelectorAll('a[href]')].map((a) => a.getAttribute('href'));
    if (block === 'person_search') {
      assert.equal(links.filter((href) => decodeURIComponent(href).includes(`<${uri}>`)).length, 1, `${file} ${uri}: search link`);
      continue;
    }
    assert.ok(links.includes(entry), `${file} ${uri}: no link ${entry}`);
    if (/^(biography|organisation|thema)_/.test(block)) { continue; }
    const card = box.querySelectorAll(`.db_entry[id="${id}"]`);
    assert.equal(card.length, 1, `${file} ${uri}: cards`);
    assert.equal(card[0].getAttribute('data-uri'), uri, `${file} ${uri}: address in the data basket`);
    assert.ok(card[0].querySelector(`a[href="${entry}"]`), `${file} ${uri}: the card links another entry`);
  }
  const cards = hits.filter(({ block }) => !/^(person|biography|organisation|thema)_/.test(block)).length;
  assert.equal(container.querySelectorAll('.db_entry').length, cards, file + ': cards without a hit');

  const source = [...document.querySelectorAll('script')].map((s) => s.textContent).find((text) => /function filter\(/.test(text));
  assert.ok(source, file + ': no filter script');
  window.$ = () => ({ click() {} }); // the button that opens all entries is Bootstrap's part
  window.eval(source + '\nwindow.filter = filter;');
  const used = [...new Set(hits.map((hit) => hit.block))];
  const buttons = [...document.querySelectorAll('#SucheErweitert input[type="radio"]')];
  assert.deepEqual(buttons.map((b) => b.value).sort(), ['all_search', ...used].sort(), file + ': filter buttons');
  const visible = () => used.filter((id) => document.getElementById(id).style.display !== 'none').sort();
  for (const button of buttons) {
    assert.equal(button.getAttribute('onchange'), 'filter(this)', `${file}: ${button.id}`);
    window.filter(button);
    assert.deepEqual(visible(), button.value === 'all_search' ? [...used].sort() : [button.value], `${file}: filter ${button.id}`);
  }
  window.close();
  console.log(`PASS ${file}: ${hits.length} hits shown once with their own link, ${buttons.length} filters`);
}
