"""Conventional SQLite relational baseline for D20; same selected real case, no model."""
from pathlib import Path
import json
import sqlite3
from decimal import Decimal
from replay import at, observed_replica, R, case

def sql_eval(cutoff, records):
    db=sqlite3.connect(':memory:')
    db.execute('CREATE TABLE evidence(id TEXT PRIMARY KEY, kind TEXT, value REAL, public_date TEXT, supersedes TEXT)')
    db.executemany('INSERT INTO evidence VALUES (?,?,?,?,?)',[(r['id'],r['kind'],r['value'],r['public_date'],r.get('supersedes')) for r in records.values()])
    active=dict(db.execute('''
       WITH eligible AS (SELECT * FROM evidence WHERE public_date <= ?)
       SELECT e.id,e.value FROM eligible e
       WHERE e.kind IN ('archived_original_abstract','archived_original_table','publisher_erratum')
       AND NOT EXISTS (SELECT 1 FROM eligible replacement WHERE replacement.supersedes=e.id)
       ORDER BY e.id
    ''',(cutoff,)))
    superseded=[r[0] for r in db.execute('''
      SELECT DISTINCT old.id FROM evidence old JOIN evidence replacement ON replacement.supersedes=old.id
      WHERE old.public_date <= ? AND replacement.public_date <= ? ORDER BY old.id
    ''',(cutoff,cutoff))]
    excluded=dict(db.execute('''SELECT id, CASE WHEN public_date IS NULL THEN 'unknown version availability' ELSE 'after cutoff' END FROM evidence
                   WHERE public_date IS NULL OR public_date > ? ORDER BY id''',(cutoff,)))
    values=set(active.values())
    status=('NO_EVIDENCE' if len(values)==0 else 'CONSISTENT' if len(values)==1 else 'CONFLICT')
    value=next(iter(values)) if len(values)==1 else None
    db.close()
    return {'cutoff_end_of_day':cutoff,'status':status,'active':active,'superseded':superseded,'excluded':excluded,'value':value}

def run():
    cases=[('before issue','2025-12-17',R),('on original issue day','2025-12-18',R),
           ('before erratum','2026-01-14',R),('on erratum day','2026-01-15',R),('retrieval day','2026-12-23',R),
           ('remove erratum','2026-12-23',{k:v for k,v in R.items() if k!='C'})]
    checks=[]
    for label,date,records in cases:
        a=at(date,records); b=sql_eval(date,records)
        checks.append({'case':label,'certificate':a['status'],'sql':b['status'],'exact_match':a==b})
    current=sql_eval(case['retrieved'],R)
    for id in ['E','F']:
        s='HOLD_UNRESOLVED' if current['status']!='CONSISTENT' else ('STALE_VALUE_OBSERVED' if R[id]['value']!=current['value'] else 'AGREES')
        checks.append({'case':f'copied value {id}','certificate':observed_replica(id),'sql':s,'exact_match':s==observed_replica(id)})
    count=sum(c['exact_match'] for c in checks)
    assert count==len(checks)
    return {'result':'equivalent on these checks','matching':count,'total':len(checks),'checks':checks,
            'limitation':'Same author, same curated evidence and decision semantics, no independent clinical expert or held-out task. SQL exact result disproves a demonstrated advantage over a conventional date/anti-join for this case; it is not proof of equivalence on all cases or a benchmark of untested competitors.'}
if __name__=='__main__':
    print(json.dumps(run(),indent=2))
