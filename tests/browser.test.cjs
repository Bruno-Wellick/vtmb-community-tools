// Exercise the embedded JS with synthetic Blob inputs. No browser or network required.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const html = fs.readFileSync(path.join(__dirname, '..', 'report.html'), 'utf8');
const fields = new Map();
for (const [,id] of html.matchAll(/\bid="([^"]+)"/g)) {
  fields.set(id, {value:'', addEventListener(){}, classList:{toggle(){}}});
}
const doc = {getElementById: id=>fields.get(id), querySelectorAll:()=>[]};
const context = {TextDecoder, document:doc};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0], context);

test('the offline tool identifies its project and language', ()=>{
  assert.match(html, /<html lang="en">/);
  assert.match(html, /aria-label="Mod ZIP file"/);
  assert.match(fields.get('out').value, /^## VTMB Community Remaster /);
});
test('issue draft has no preset hardware or user', ()=>{
  assert.match(fields.get('out').value,/\[GPU\]/);
  assert.match(fields.get('out').value,/\[version\]/);
});
test('PresentMon numbers and UTF-8 header',async()=>{
  const text='\ufeffApplication;MsBetweenPresents\n'+'example;16,00\n'.repeat(98)+'example;25\nexample;40\nexample;NA\n';
  const m=await context.analyzeCSV(new Blob([text]));
  assert.equal(m.fps.toFixed(1),'61.2');
  assert.equal(m.p99,25);
  assert.equal(m.skip,1);
  assert.match(context.csvSummary(m), /^61[.]2 presents\/s .*P99 25[.]00 ms$/);
});
test('rejects mixed samples and truncated archives',async()=>{
  const csv='ProcessID,MsBetweenPresents\n'+'1,25\n'.repeat(100)+'2,25\n';
  await assert.rejects(context.analyzeCSV(new Blob([csv])),/multiple processes or swap chains/);
  await assert.rejects(context.inspectZip(new Blob(['bad'])),/ZIP end record is missing/);
});
test('ZIP64 entries with matching sizes and CRC, no names in summary',async()=>{
  const script=[
    'import io, sys, zipfile',
    'buf=io.BytesIO()',
    'zipfile.ZIP64_LIMIT=40',
    'with zipfile.ZipFile(buf,"w") as z:',
    '    z.writestr("private/a.DDS", b"x"*100)',
    '    z.writestr("private/b.dds", b"x"*100)',
    'sys.stdout.buffer.write(buf.getvalue())'
  ].join('\n');
  const bytes=execFileSync(process.env.PYTHON || (process.platform==='win32'?'python':'python3'),['-c',script]);
  const z=await context.inspectZip(new Blob([bytes]));
  assert.equal(z.raw,200);
  assert.equal(z.groups,1);
  assert.equal(z.types[0][0],'.dds');
  assert.ok(!JSON.stringify(z).includes('private'));
});
