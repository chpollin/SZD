// The data attributes the data basket stores, on the correspondence index and one Konvolut in
// both languages, checked against the TEI each page was built from. The basket shows an entry
// without the heading of the page, so the entry itself has to name both correspondents. A hit on
// a search page stores the titles of its catalogue page, a hit of the correspondence index all fields.
// The location is a name everywhere, on a catalogue page the one of the record, on a search page the
// one of the repository index, because a hit names only the index entry.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { JSDOM } from 'jsdom';
import assert from 'node:assert/strict';
import { buildDir } from './paths.mjs';
import { dataRoot } from '../harness.mjs';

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
			assert.equal(document.getElementById(id).dataset.location.trim(), text(record.getElementsByTagName('repository')[0]), `${file} ${id}: location`);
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

// location and shelfmark of an autograph stand in its provenance, not in an msIdentifier
{
	const page = 'szd-Autographen';
	const tei = new JSDOM(readFileSync(resolve(buildDir, page + '.input.xml'), 'utf8'), { contentType: 'text/xml' }).window.document;
	for (const file of [page + '.html', page + '.en.html']) {
		const { document } = new JSDOM(readFileSync(resolve(buildDir, file), 'utf8')).window;
		let located = 0;
		for (const record of tei.getElementsByTagName('biblFull')) {
			const id = record.getAttribute('xml:id');
			const current = [...record.getElementsByTagName('provenance')].filter((p) => !p.hasAttribute('type'));
			const first = (name) => text(current.flatMap((p) => [...p.children].filter((c) => c.localName === 'span')).flatMap((span) => [...span.children].filter((c) => c.localName === name))[0]);
			const { location, signature } = document.getElementById(id).dataset;
			assert.deepEqual([location.trim(), signature], [first('orgName'), first('idno') || id], `${file} ${id}: location and shelfmark`);
			located += first('orgName') !== '';
		}
		assert.ok(located > 0, file + ': the autographs name a location');
		console.log(`OK ${file}: ${located} locations`);
	}
}

const repositories = new Map([...new JSDOM(readFileSync(resolve(dataRoot, 'data/Index/Location/SZDSTA.xml'), 'utf8'), { contentType: 'text/xml' }).window.document
	.getElementsByTagName('org')].map((org) => [org.getAttribute('xml:id'), text(org.getElementsByTagName('orgName')[0])]));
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
	const locations = new Map();
	for (const [, uri, id] of hits.matchAll(/<result>(?:(?!<\/result>)[\s\S])*?<re uri="([^"]+)"(?:(?!<\/result>)[\s\S])*?<lo uri="[^"]*#([^"]+)"/g)) {
		if (!locations.has(uri)) { locations.set(uri, id); }
	}
	assert.ok(locations.size > 0, file + ': the hit list names locations');
	let bundles = 0;
	for (const entry of document.querySelectorAll('.db_entry')) {
		const catalogue = catalogues[entry.id.split('.')[0]];
		const stored = { ...entry.dataset };
		if (catalogue === 'szd-Korrespondenzen') {
			bundles++;
			assert.deepEqual(stored, catalogueEntry(catalogue, entry.id), `${file} ${entry.id}`);
		} else if (catalogue) {
			assert.equal(stored.location.trim(), repositories.get(locations.get(stored.uri)) || '', `${file} ${entry.id}: location`);
			if (file.endsWith('.en.html')) { continue; }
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
