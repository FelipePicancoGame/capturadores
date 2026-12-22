// Run with node tools/mobile-pack.test.cjs. Isolate the fixture from both builds.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {tmpdir} = require('node:os');
const {execFileSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const dir = fs.mkdtempSync(path.join(tmpdir(), 'mobile-test-'));
try {
  const at = name => path.join(dir, name);
  for (const name of ['app-ios','app-android','tools','icones','blobs','assets']) fs.mkdirSync(at(name));
  fs.copyFileSync(path.join(__dirname,'mobile-pack.cjs'), at('tools/mobile-pack.cjs'));
  const data = Buffer.from([0,255,2,1]);
  const sha = createHash('sha256').update(data).digest('hex');
  const files = ['assets/old.webp','blobs/changed.mp3','assets/new.webp','assets/used.webp','blobs/123abc.webp'];
  for (const name of files) fs.writeFileSync(at(name), data);
  fs.writeFileSync(at('blobs/changed.mp3'), 'updated');
  fs.writeFileSync(at('index.html'), '<img src="assets/used.webp"><script>const k="123abc"</script>');
  for (const name of ['manifest.webmanifest','privacidade.html']) fs.writeFileSync(at(name), '{}');
  fs.writeFileSync(at('tools/mobile-exclusions.json'), JSON.stringify(Object.fromEntries(
    files.filter(n=>n!=='assets/new.webp').map(n=>[n,sha]))));
  for (const app of ['app-ios','app-android']) {
    for (const full of ['1','0']) {
      execFileSync(process.execPath, [at('tools/mobile-pack.cjs')], {cwd: at(app),env:{...process.env,MOBILE_FULL:full}});
      for (const name of files) {
        const dest = at(app+'/www/'+name);
        if (full==='0' && name==='assets/old.webp') assert(!fs.existsSync(dest));
        else assert.deepEqual(fs.readFileSync(dest),fs.readFileSync(at(name)));
      }
      assert.deepEqual(fs.readFileSync(at('assets/old.webp')),data);
    }
  }
  console.log('Mobile packaging checks passed');
} finally {
  fs.rmSync(dir,{recursive:true,force:true});
}
