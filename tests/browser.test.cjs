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
});
test('rejects mixed samples and truncated archives',async()=>{
  const csv='ProcessID,MsBetweenPresents\n'+'1,25\n'.repeat(100)+'2,25\n';
  await assert.rejects(context.analyzeCSV(new Blob([csv])),/mezcla/);
  await assert.rejects(context.inspectZip(new Blob(['bad'])),/ZIP/);
});
function zipBlob(entries, {zip64=false, deflate=[]}={}) {
  const script=[
    'import io, json, sys, zipfile',
    'buf=io.BytesIO()',
    'entries, zip64, deflate=json.load(sys.stdin)',
    'if zip64: zipfile.ZIP64_LIMIT=40',
    'with zipfile.ZipFile(buf,"w") as z:',
    '    for name, size in entries:',
    '        method=zipfile.ZIP_DEFLATED if name in deflate else zipfile.ZIP_STORED',
    '        z.writestr(name, b"x"*size, method)',
    'sys.stdout.buffer.write(buf.getvalue())'
  ].join('\n');
  const python=process.env.PYTHON || (process.platform==='win32'?'python':'python3');
  return new Blob([execFileSync(python,['-c',script],{input:JSON.stringify([entries,zip64,deflate])})]);
}
function zipDraft(z) {
  context.sample=z;
  vm.runInContext('state.zip=sample; draft(); state.zip=null',context);
  return fields.get('out').value;
}
test('ZIP64 entries with matching sizes and CRC, no names in summary',async()=>{
  const z=await context.inspectZip(zipBlob([['private/a.DDS',100],['private/b.dds',100]],{zip64:true}));
  assert.equal(z.raw,200);
  assert.equal(z.groups,1);
  assert.equal(z.types[0][0],'.dds');
  assert.ok(!JSON.stringify(z).includes('private'));
});
test('ZIP64 top seven and remaining formats account for the whole payload',async()=>{
  const z=await context.inspectZip(zipBlob([
    ['private/',0],['private/plain',80],['private/a.DDS',40],['private/b.dds',30],
    ['a.wav',50],['a.vtf',40],['a.vmt',30],['a.mdl',20],['a.txt',10],['a.bin',10],['a.dat',10]
  ],{zip64:true}));
  assert.equal(z.packed,320);
  assert.deepEqual(Array.from(z.types,row=>Array.from(row)),[
    ['other',80],['.dds',70],['.wav',50],['.vtf',40],['.vmt',30],['.mdl',20],['.txt',10],['remaining',20]
  ]);
  assert.equal(z.types.reduce((sum,[,size])=>sum+size,0),z.packed);
  const text=zipDraft(z);
  assert.match(text,/\.txt — 10 bytes \(3\.13%\)/);
  assert.match(text,/Remaining formats — 20 bytes \(6\.25%\)/);
  assert.doesNotMatch(text,/private|\.bin|\.dat/);
});
test('ZIP ranking uses compressed bytes even for the largest logical file',async()=>{
  const entries=Array.from({length:7},(_,i)=>['file.t'+i,100]);
  entries.push(['large.dat',4096]);
  const z=await context.inspectZip(zipBlob(entries,{deflate:['large.dat']}));
  assert.equal(z.raw,4796);
  assert.ok(z.packed>700 && z.packed<800);
  assert.deepEqual(Array.from(z.types[7]),['remaining',z.packed-700]);
});
test('ZIP remainder appears only past seven formats, even with zero payload',async()=>{
  const entries=Array.from({length:8},(_,i)=>['empty.t'+i,0]);
  const seven=await context.inspectZip(zipBlob(entries.slice(0,7)));
  assert.equal(seven.types.length,7);
  assert.doesNotMatch(zipDraft(seven),/Remaining/);
  const eight=await context.inspectZip(zipBlob(entries));
  assert.equal(eight.types.length,8);
  const text=zipDraft(eight);
  assert.match(text,/Remaining formats — 0 bytes \(0\.00%\)/);
  assert.equal(text.match(/\(0\.00%\)/g).length,8);
});
