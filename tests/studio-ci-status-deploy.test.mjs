import assert from 'node:assert/strict';
import test from 'node:test';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync, symlinkSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
const script = fileURLToPath(new URL('../scripts/deploy-studio-ci-status.sh', import.meta.url));
function fixture(t) {
  const root = mkdtempSync(join(tmpdir(), 'omi-studio-feed-'));
  t.after(() => rmSync(root, {recursive:true,force:true}));
  const home = join(root,'home'), site=join(root,'site'), incoming=join(home,'.omi-website-deploy','incoming');
  mkdirSync(incoming,{recursive:true}); mkdirSync(join(site,'evidence'),{recursive:true});
  writeFileSync(join(site,'index.html'),'normative content');
  const dest=join(site,'evidence','studio-ci-status.json');
  writeFileSync(dest,'old');
  return {dest,site,home,incoming};
}
function publish(f, n, content, options={}) {
  writeFileSync(join(f.incoming,'studio-ci-'+n+'.json'),content);
  return spawnSync('bash',[script,String(n),options.checksum || createHash('sha256').update(content).digest('hex')], {
    env:{...process.env,HOME:f.home,OMI_SITE_DEPLOY_TEST_MODE:'1',OMI_SITE_DEPLOY_TEST_TARGET:f.site,OMI_SITE_DEPLOY_TEST_FAIL:options.fail?'1':'0'},
    encoding:'utf8',
  });
}
test('publishes only the feed; old workflows cannot overwrite a newer publication', t => {
  const f=fixture(t);
  assert.equal(publish(f,100,'new').status,0);
  assert.equal(publish(f,99,'stale').status,0);
  assert.equal(readFileSync(f.dest,'utf8'),'new');
  assert.equal(readFileSync(join(f.site,'index.html'),'utf8'),'normative content');
});
test('failed verification, tampering and managed paths preserve the old feed', t => {
  const f=fixture(t);
  assert.notEqual(publish(f,200,'new',{fail:true}).status,0);
  assert.equal(readFileSync(f.dest,'utf8'),'old');
  assert.notEqual(publish(f,201,'new',{checksum:'0'.repeat(64)}).status,0);
  writeFileSync(join(f.home,'.omi-website-deploy','managed-files.txt'),'evidence/studio-ci-status.json\n');
  assert.notEqual(publish(f,202,'new').status,0);
  assert.equal(readFileSync(f.dest,'utf8'),'old');
});
test('symlinked target is rejected',t=>{
  const f=fixture(t); rmSync(f.dest); symlinkSync(join(f.site,'index.html'),f.dest);
  assert.notEqual(publish(f,300,'new').status,0);
  assert.equal(readFileSync(join(f.site,'index.html'),'utf8'),'normative content');
});
