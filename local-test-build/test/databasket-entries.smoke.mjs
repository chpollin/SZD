// The data attributes the data basket stores, on the correspondence index and one Konvolut in
// both languages, checked against the TEI each page was built from. The basket shows an entry
// without the heading of the page, so the entry itself has to name both correspondents.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JSDOM } from 'jsdom';
import assert from 'node:assert/strict';
import { buildDir } from './paths.mjs';

const text = (node) => (node ? node.textContent.replace(/\s+/g, ' ').trim() : '');
const named = (action) => [...action.children].filter((e) => ['persName', 'name', 'orgName'].includes(e.localName) && text(e));
// surname, or the whole name where the TEI does not divide it
const key = (name) => text(name.getElementsByTagName('surname')[0]) || text(name);

for (const page of ['szd-Korrespondenzen', 'szd-Konvolut']) {
	const tei = new JSDOM(readFileSync(resolve(buildDir, page + '.input.xml'), 'utf8'), { contentType: 'text/xml' }).window.document;
	const records = [...tei.getElementsByTagName('biblFull')];
	for (const file of [page + '.html', page + '.en.html']) {
		const { document } = new JSDOM(readFileSync(resolve(buildDir, file), 'utf8')).window;
		let bundlesToOthers = 0;
		for (const record of records) {
			const id = record.getAttribute('xml:id');
			const { author = '', title = '', titleEn = '' } = document.getElementById(id).dataset;
			const actions = [...record.getElementsByTagName('correspAction')];
			const senders = actions.filter((a) => a.getAttribute('type') === 'sent').flatMap(named);
			assert.equal(author !== '', senders.length > 0, `${file} ${id}: author "${author}" for ${senders.length} named sender(s)`);
			for (const sender of senders.filter((s) => s.localName !== 'orgName')) {
				assert.ok(author.includes(key(sender)), `${file} ${id}: sender ${key(sender)} missing in "${author}"`);
			}
			const titles = [...record.getElementsByTagName('titleStmt')[0].children].filter((e) => e.localName === 'title');
			const english = titles.find((t) => t.getAttribute('xml:lang') === 'en' && !t.getAttribute('type'));
			assert.ok(title.startsWith(text(titles[0])), `${file} ${id}: title "${title}"`);
			assert.ok(titleEn.startsWith(text(english)), `${file} ${id}: English title "${titleEn}"`);
			const toZweig = [...record.getElementsByTagName('correspDesc')].some((d) => d.getAttribute('type') === 'toZweig');
			if (page === 'szd-Korrespondenzen' && !toZweig) {
				bundlesToOthers++;
				for (const recipient of actions.filter((a) => a.getAttribute('type') === 'received').flatMap(named)) {
					const added = [title.slice(text(titles[0]).length), titleEn.slice(text(english).length)];
					assert.ok(added.every((part) => part.includes(key(recipient))), `${file} ${id}: recipient ${key(recipient)} missing in "${title}" or "${titleEn}"`);
				}
			}
		}
		if (page === 'szd-Korrespondenzen') { assert.ok(bundlesToOthers > 0, 'the index holds bundles Zweig wrote'); }
		console.log(`OK ${file}: ${records.length} entries`);
	}
}
