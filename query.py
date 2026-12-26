import os,json,subprocess,re
from pathlib import Path
base=Path(__file__).resolve().parent
bins=base/'node_modules/.bin'
for name in ('prior','updated'):
 d=base/name; home=d/'home'
 env={'PATH':os.environ['PATH'],'HOME':str(home),'TMPDIR':str(d/'cache')}
 cfg=home/'.knolo/box/knolo-mcp-shared.json'
 c=json.loads(cfg.read_text()); c['mounts'][0]['path']=str(d/'export/skills.v5')
 copied=d/'mount.json';copied.write_text(json.dumps(c))
 p=subprocess.Popen([str(bins/'knolo-mcp'),'--config',str(copied)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env,cwd=d)
 def call(id,method,params):
  p.stdin.write(json.dumps({'jsonrpc':'2.0','id':id,'method':method,'params':params})+'\n');p.stdin.flush()
  r=json.loads(p.stdout.readline());assert r.get('id')==id and 'error' not in r,r
  return r
 try:
  call(1,'initialize',{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'public-evidence-demo','version':'0.1'}})
  p.stdin.write(json.dumps({'jsonrpc':'2.0','method':'notifications/initialized'})+'\n');p.stdin.flush()
  call(2,'tools/list',{})
  raw=call(3,'tools/call',{'name':'knolo_search','arguments':{'query':'mmwr741 evidence record provenance','imageIds':['skills'],'limit':10}})
  r=raw['result']['structuredContent']; recs=[json.loads(re.search(r'RECORD_JSON (.+)',h['excerpt']).group(1)) for h in r['hits']]
  recs.sort(key=lambda x:x['id'])
  print(name,[x['id'] for x in recs],len(r['receipts']))
  assert [x['id'] for x in recs]==list('AB' if name=='prior' else 'ABCDEF')
  (d/'query.json').write_text(json.dumps(r,indent=2)+'\n')
  (d/'retrieved.json').write_text(json.dumps(recs,indent=2)+'\n')
  receipt=r['receipts'][0]['receiptId']
 finally:
  p.terminate();p.wait(timeout=5)
 def run(*args):
  return subprocess.run([str(bins/'knolo'),*map(str,args)],env=env,cwd=d,text=True,capture_output=True,check=True)
 run('receipt','export',receipt,'--config',copied,'--out',d/'receipt.json','--redact')
 for verb in ('verify','cite'):
  out=run('receipt',verb,d/'receipt.json','--pack',d/'export/skills.v5').stdout
  (d/(verb+'.json')).write_text(out)
  print(verb,out)
