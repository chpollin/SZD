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
  entry.querySelector('h4 a').dispatchEvent(new window.MouseEvent('click', { bubbles: true, cancelable: true }));
  const footer = entry.querySelector('.card-footer');
  assert.ok(footer && !entry.querySelector('.kla-foot'), 'the footer replaces the plain permalink');
  assert.ok(!/KLA(ID|REF|TITLE|IMPRINT)/.test(footer.outerHTML), 'no placeholder left');
  assert.ok(footer.querySelector('.permalink-box').textContent.includes('https://stefanzweig.digital/o:szd.klawiter#' + entry.id));
  assert.equal(footer.querySelector('.kla-cite a').getAttribute('href'), `https://stefanzweig.digital/o:szd.klawiter/sdef:TEI/get?locale=${locale ? 'en' : 'de'}#${entry.id}`);
  for (const button of footer.querySelectorAll('[data-target]')) assert.ok(document.getElementById(button.dataset.target.slice(1)), button.dataset.target);
}
console.log('OK Klawiter sidebar filter and entry footer, both languages');
