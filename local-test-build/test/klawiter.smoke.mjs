// The sidebar filter and the footer template of the Klawiter bibliography (js/klawiter.js), on the
// rendered category page and in jsdom.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JSDOM } from 'jsdom';
import { root } from '../harness.mjs';
import { buildDir } from './paths.mjs';

for (const locale of ['', '.en']) {
  const html = readFileSync(resolve(buildDir, 'szd-klawiter.kla.fiction.volumes.german' + locale + '.html'), 'utf8');
  const dom = new JSDOM(html, { runScripts: 'outside-only', url: 'https://gams.uni-graz.at/o:szd.klawiter/sdef:TEI/get' });
  const { window } = dom, { document } = window;
  window.matchMedia = () => ({ matches: true, addEventListener() {} });
  window.eval(readFileSync(resolve(root, 'js/klawiter.js'), 'utf8'));
  document.dispatchEvent(new window.Event('DOMContentLoaded'));
  assert.ok(document.querySelector('.kla-sidebar-mobile').open, 'sidebar open on a wide screen');

  const tree = document.querySelector('.kla-tree');
  const input = document.querySelector('.kla-sidebar-filter');
  const links = () => [...tree.querySelectorAll('a')].filter(a => !a.closest('[hidden]'));
  const all = links().length;
  const openBefore = tree.querySelectorAll('details[open]').length;
  const filter = (text) => { input.value = text; input.dispatchEvent(new window.Event('input')); };
  filter(locale ? 'Italian' : 'Italienisch');
  assert.ok(links().length > 1 && links().length < all / 4, 'a language leaves its links only');
  assert.ok(links().every(a => /Italian|Italienisch/.test(a.textContent)));
  assert.ok(links().every(a => [...tree.querySelectorAll('details')].filter(d => d.contains(a)).every(d => d.open)), 'groups of a hit are open');
  filter('xyzxyz');
  assert.equal(links().length, 0);
  filter('');
  assert.equal(links().length, all, 'an empty query shows everything');
  assert.equal(tree.querySelectorAll('details[open]').length, openBefore, 'and restores the open groups');

  const entry = document.querySelector('.entry[id^="SZDKLA."]');
  assert.ok(entry.querySelector('.kla-foot').href.endsWith('#' + entry.id), 'without the script the permalink is a plain link');
  entry.open = true;
  entry.dispatchEvent(new window.Event('toggle'));
  const footer = entry.querySelector('.card-footer');
  assert.ok(footer && !entry.querySelector('.kla-foot'), 'the footer replaces the plain permalink');
  assert.ok(!/KLA(ID|REF|TITLE|IMPRINT)/.test(footer.outerHTML), 'no placeholder left');
  assert.ok(footer.querySelector('.permalink-box').textContent.includes('https://stefanzweig.digital/o:szd.klawiter#' + entry.id));
  assert.equal(footer.querySelector('.kla-cite a').getAttribute('href'), `https://stefanzweig.digital/o:szd.klawiter/sdef:TEI/get?locale=${locale ? 'en' : 'de'}#${entry.id}`);
  for (const button of footer.querySelectorAll('[data-target]')) assert.ok(document.getElementById(button.dataset.target.slice(1)), button.dataset.target);

  // Among several publications each line is cited on its own, and its fragment opens the entry around it.
  const line = document.querySelector('.kla-editions > li');
  line.querySelector('.kla-foot').dispatchEvent(new window.MouseEvent('click', { bubbles: true, cancelable: true }));
  assert.ok(line.querySelector('.permalink-box').textContent.includes('#' + line.id));
  assert.ok(!line.closest('details').open);
  window.location.hash = line.id;
  window.dispatchEvent(new window.Event('hashchange'));
  assert.ok(line.closest('details').open, 'a permalink opens its entry');

  // One page of the wiki is one entry: one row opens all of it, and nothing in it opens again.
  for (const block of document.querySelectorAll('.kla-block')) {
    assert.equal(block.querySelectorAll('details').length, 1, block.id);
    assert.equal(block.querySelectorAll('.kla-quote').length, 1, block.id + ' shows the text of Klawiter once');
    const heading = block.querySelector('h3').textContent.trim();
    for (const title of block.querySelectorAll('.kla-f-title')) {
      assert.ok(title.querySelector('dd').textContent.trim() !== heading || title.matches('.kla-line > :only-child'), block.id + ' repeats its title');
    }
    for (const list of block.querySelectorAll('.kla-line')) assert.ok(list.textContent.trim(), block.id + ' has an empty line');
  }
  const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
  assert.equal(new Set(ids).size, ids.length, 'ids are unique');
}
// An entry from which no publication was read is shown with Klawiter's text, and an entry without a
// category is reachable: the start page counts as many as its view shows.
const page = (mode) => new JSDOM(readFileSync(resolve(buildDir, `szd-klawiter${mode}.html`), 'utf8')).window.document;
const symposia = [...page('.kla.symposia-and-exhibitions.0.0').querySelectorAll('.kla-block')];
const bare = symposia.filter(b => !b.querySelector('.szd-metadata, .kla-editions'));
assert.ok(bare.length > 30, 'symposia without a publication are shown');
assert.ok(bare.every(b => b.querySelector('h3').textContent.trim() && (b.querySelector('.kla-quote')?.textContent.trim() || b.querySelector('.card-body > p:not(.kla-evidence)'))), 'each with title and text or a note');
const count = page('').querySelector('.kla-genres a[href*="mode=kla.uncategorised&"]').parentElement.querySelector('.kla-count').textContent;
assert.equal(parseInt(count, 10), page('.kla.uncategorised').querySelectorAll('.kla-block').length);
// A permalink names the entry only, and the start page leads on to the view that shows it.
const start = page('');
const places = JSON.parse(start.getElementById('kla-places').textContent);
const shown = Object.values(places).flatMap(pages => pages.split(' '));
assert.equal(new Set(shown).size, shown.length, 'every entry has one view');
for (const view of ['fiction.volumes.german', 'secondary-literature.authors.french', 'symposia-and-exhibitions.0.0', 'uncategorised']) {
  const list = page('.kla.' + view);
  for (const id of places[view].split(' ')) assert.ok(list.getElementById('src-wiki-' + id), `${view} shows ${id}`);
}
const lead = (url) => {
  const dom = new JSDOM(start.documentElement.outerHTML, { runScripts: 'outside-only', url });
  // jsdom cannot navigate, so the script gets a window whose location records the target
  const { window } = dom;
  let target = null;
  const location = { href: url, hash: new URL(url).hash, replace(href) { target = href; } };
  window.matchMedia = () => ({ matches: true, addEventListener() {} });
  window.eval(`(function (location, realWindow) { const window = new Proxy(realWindow, { get: (w, k) => k === 'location' ? location : typeof w[k] === 'function' && k !== 'URL' ? w[k].bind(w) : w[k] });${readFileSync(resolve(root, 'js/klawiter.js'), 'utf8')}})`)(location, window);
  window.document.dispatchEvent(new window.Event('DOMContentLoaded'));
  return target;
};
const own = page('.kla.fiction.volumes.german').querySelector('.entry[id^="SZDKLA."]').id;
const base = 'https://stefanzweig.digital/o:szd.klawiter';
const ownView = Object.keys(places).find(view => places[view].split(' ').includes(own.split('.')[1]));
assert.equal(lead(`${base}/sdef:TEI/get?locale=en#${own}`), `${base}/sdef:TEI/get?locale=en&mode=kla.${ownView}#${own}`);
assert.equal(lead(base), null, 'without a fragment the start page stays');
assert.equal(lead(base + '#SZDKLA.999999.1'), null, 'and with an unknown one');
// The source often labels an issue itself ("No. 16", "Vol. 9"), the page labels it once.
const authors = page('.kla.secondary-literature.authors.french').querySelector('.kla-block').parentElement.textContent;
assert.ok(/, Nr\. \d/.test(authors), 'issues are labelled');
assert.ok(!/Nr\.\s+(No|Vol)\./.test(authors), 'no label is doubled');
console.log('OK Klawiter sidebar filter, entry footer and entries without publication, both languages');
