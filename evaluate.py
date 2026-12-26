"""Verify the two saved pack receipts and evaluate the retrieved facts.
A fresh MCP query, not a cached unverified transcript, is recommended for independent replay."""
from pathlib import Path
import json,os,subprocess,re
from replay import at, observed_replica
from compare_sql import sql_eval
p=Path(__file__).resolve().parent; bins=p/'node_modules/.bin'
def verify(pname, bundle, image):
 d=p/pname; env={'PATH':os.environ['PATH'],'HOME':str(d/'home'),'TMPDIR':str(d/'cache')}
 return subprocess.run([str(bins/'knolo'),'receipt','verify',str(bundle),'--pack',str(image)],text=True,capture_output=True,env=env,cwd=d)
records={}
for name in ('prior','updated'):
 d=p/name; bundle=json.loads((d/'receipt.json').read_text())
 result=verify(name,d/'receipt.json',d/'export/skills.v5')
 assert result.returncode==0 and json.loads(result.stdout)['ok']
 q=json.loads((d/'query.json').read_text())
 # The receipt records hit IDs; plain-text transcript is a separate artifact.
 rr=bundle['receipt']['queryResult']
 assert rr['stateRoot']==q['receipts'][0]['stateRoot'] and rr['resultRoot']==q['receipts'][0]['resultRoot']
 assert {h['objectId'] for h in q['hits']}=={h['objectId'] for h in rr['hits']}
 found=[json.loads(re.search(r'RECORD_JSON (.+)',h['excerpt']).group(1)) for h in q['hits']]
 records[name]={x['id']:x for x in found}
 assert sorted(records[name])==list('AB' if name=='prior' else 'ABCDEF')
expected=[('prior','2026-01-16','CONFLICT',None),('updated','2026-01-16','CONSISTENT',21.7),('prior','2026-01-14','CONFLICT',None),('updated','2026-01-14','CONFLICT',None),('updated','2025-12-17','NO_EVIDENCE',None)]
tests=[]
for name,date,status,value in expected:
 a=at(date,records[name]);b=sql_eval(date,records[name])
 tests.append({'fixture':name,'cutoff':date,'expected':[status,value],'actual':[a['status'],a['value']],'sql':[b['status'],b['value']],'passed':(a['status'],a['value'])==(status,value) and a==b})
for id in ('E','F'):
 a=observed_replica(id,records['updated']);b=sql_eval('2026-12-23',records['updated'])
 sql='STALE_VALUE_OBSERVED' if b['status']=='CONSISTENT' and records['updated'][id]['value']!=b['value'] else 'HOLD'
 tests.append({'fixture':'updated replica '+id,'expected':'STALE_VALUE_OBSERVED','actual':a,'sql':sql,'passed':a==sql=='STALE_VALUE_OBSERVED'})
cross=verify('prior',p/'prior/receipt.json',p/'updated/export/skills.v5')
rev=verify('updated',p/'updated/receipt.json',p/'prior/export/skills.v5')
changed=p/'updated/cache/mutated.v5'; bb=bytearray((p/'updated/export/skills.v5').read_bytes()); bb[-1]^=1;changed.write_bytes(bb)
tamper=verify('updated',p/'updated/receipt.json',changed)
neg=[{'case':key,'exit':r.returncode,'stderr':r.stderr.strip(),'passed':r.returncode!=0} for key,r in [('prior receipt with updated image',cross),('updated receipt with prior image',rev),('mutated updated image',tamper)]]
result={'temporal_cases':tests,'integrity_negative_controls':neg,'limitations':'Same manually selected D20 case and same author, not independent or held out. Both original and updated receipts verify; validity alone cannot determine dates or truth. SQL matches semantic result. The MCP transcript is separate; only receipt is verified, regenerate query to check excerpts. No live source revalidation, clinical inference, or guaranteed prize.'}
assert all(t['passed'] for t in tests+neg),result
(p/'results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
