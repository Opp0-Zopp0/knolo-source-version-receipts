import json,os,subprocess,sys
from pathlib import Path
base=Path(__file__).resolve().parent
case=json.loads((base/'case.json').read_text())
bins=base/'node_modules/.bin'
for name,records in [('prior',case['records'][:2]),('updated',case['records'])]:
 d=base/name; home=d/'home'; skills=home/'skills'; managed=home/'managed-skills'
 for p in (skills,managed,d/'cache',d/'export'):p.mkdir(parents=True,exist_ok=True)
 for rec in records:
  folder=skills/('record-'+rec['id'].lower());folder.mkdir(exist_ok=True)
  (folder/'SKILL.md').write_text('---\nname: record-'+rec['id'].lower()+'\ndescription: Publicly documented MMWR correction evidence record.\n---\n\nmmwr741 evidence record provenance\n\n'+
    'RECORD_JSON '+json.dumps(rec,ensure_ascii=True,separators=(',',':'))+'\n\n'+
    'Publication provenance only. Facts curated December 23, 2026; not clinical advice. No historical web snapshot is claimed.\n')
 env={'PATH':os.environ['PATH'],'HOME':str(home),'TMPDIR':str(d/'cache')}
 cfg=home/'box.config.json'
 def run(*args):
  return subprocess.run([str(bins/'knolo-box'),*map(str,args)],env=env,cwd=d,text=True,capture_output=True,check=True)
 print(run('init','--config',cfg,'--skills',skills,'--managed-skills',managed,'--agent','publisher').stdout)
 print(run('build','--config',cfg).stdout)
 print(run('export','--config',cfg,'--out',d/'export','--license','Apache-2.0','--scope','skills').stdout)
