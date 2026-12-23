// The data attributes the data basket stores, on the correspondence index and one Konvolut in
// both languages, checked against the TEI each page was built from. The basket shows an entry
// without the heading of the page, so the entry itself has to name both correspondents. A hit on
// a search page stores the titles of its catalogue page, a hit of the correspondence index all fields.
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

const catalogues = { SZDKOR: 'szd-Korrespondenzen', SZDMSK: 'szd-Werke', SZDLEB: 'szd-Lebensdokumente', SZDAUT: 'szd-Autographen', SZDBIB: 'szd-Bibliothek' };
const datasets = new Map();
const catalogueEntry = (page, id) => {
	if (!datasets.has(page)) {
		const { document } = new JSDOM(readFileSync(resolve(buildDir, page + '.html'), 'utf8')).window;
		datasets.set(page, new Map([...document.querySelectorAll('.db_entry')].map((e) => [e.id, { ...e.dataset }])));
	}
	return datasets.get(page).get(id);
};
for (const file of ['szd-Suche.html', 'szd-Suche.en.html', 'szd-Suche-Volltext.html', 'szd-Suche-Volltext.en.html']) {
	const { document } = new JSDOM(readFileSync(resolve(buildDir, file), 'utf8')).window;
	const hits = readFileSync(resolve(buildDir, file.replace(/(\.en)?\.html$/, '.input.xml')), 'utf8');
	let bundles = 0;
	for (const entry of document.querySelectorAll('.db_entry')) {
		const catalogue = catalogues[entry.id.split('.')[0]];
		const stored = { ...entry.dataset };
		if (catalogue === 'szd-Korrespondenzen') {
			bundles++;
			assert.deepEqual(stored, catalogueEntry(catalogue, entry.id), `${file} ${entry.id}`);
		} else if (catalogue && !file.endsWith('.en.html')) {
			// both hit lists were queried in German, so only the German pages mark the right
			// title, and they are older than some English titles of the TEI
			const { title, titleEn } = catalogueEntry(catalogue, entry.id);
			const expected = titleEn && hits.includes(`>${titleEn}</t>`) ? titleEn : undefined;
			assert.deepEqual([stored.title, stored.titleEn], [title, expected], `${file} ${entry.id}: titles`);
		}
	}
	assert.ok(bundles > 0, file + ': the hit list holds a hit of the correspondence index');
	console.log(`OK ${file}: ${document.querySelectorAll('.db_entry').length} hits`);
}
