'use strict';
// Run from app-ios or app-android via npm run www. Never alter the web edition.
// MOBILE_FULL=1 restores the original full package for regression comparisons.
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const audited = require('./mobile-exclusions.json');
const root = path.resolve(__dirname, '..');
const app = process.cwd();
if (!['app-ios', 'app-android'].some(name => app === path.join(root, name))) {
  throw new Error('Run npm run www in app-ios or app-android');
}
const output = path.join(app, 'www');
const entries = ['index.html', 'manifest.webmanifest', 'privacidade.html', 'assets', 'blobs', 'icones'];
const files = [];
const source = [];
function collect(rel) {
  const abs = path.join(root, rel);
  const stat = fs.lstatSync(abs);
  if (stat.isDirectory()) {
    for (const name of fs.readdirSync(abs)) collect(rel + '/' + name);
  } else if (stat.isFile()) {
    files.push({rel, abs, size:stat.size});
    if (/\.(?:html?|css|[cm]?js|json|webmanifest|svg|xml)$/i.test(rel)) {
      source.push(fs.readFileSync(abs, 'utf8'));
    }
  } else {
    throw new Error('Unexpected mobile resource: ' + rel);
  }
}
entries.forEach(collect);
// Only omit audited versions. Never deduplicate by filename or hash alone:
// the engine builds paths at runtime (e.g. chapter art, fonts and map pieces).
const tokens = new Set(source.join('\n').toLowerCase().match(/[a-z0-9_-]+/g) || []);
const full = process.env.MOBILE_FULL === '1';
function omit({rel, abs}) {
  if (full || !Object.hasOwn(audited, rel)) return false;
  const stem = path.parse(rel).name.toLowerCase();
  if (tokens.has(stem)) return false;
  return createHash('sha256').update(fs.readFileSync(abs)).digest('hex') === audited[rel];
}
let saved = 0, bytes = 0, count = 0;
fs.rmSync(output, {recursive:true, force:true});
fs.mkdirSync(output);
for (const item of files) {
  if (omit(item)) {
    saved += item.size;
    continue;
  }
  const dest = path.join(output, item.rel);
  fs.mkdirSync(path.dirname(dest), {recursive:true});
  fs.copyFileSync(item.abs, dest);
  bytes += item.size;
  count++;
}
console.log('www:', count, 'files,', bytes, 'bytes. Excluded:', files.length-count, 'files,', saved, 'bytes.');
