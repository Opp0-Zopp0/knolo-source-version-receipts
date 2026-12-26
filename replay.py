"""One manually curated case; no Internet, model, clinical or ontology inference."""
import json
from decimal import Decimal
from pathlib import Path
case=json.loads(Path(__file__).with_name('case.json').read_text())
R={r['id']:r for r in case['records']}
def at(cutoff, records=R):
    eligible={k:r for k,r in records.items() if r['public_date'] and r['public_date']<=cutoff}
    blocked={k:('unknown version availability' if r['public_date'] is None else 'after cutoff')
             for k,r in records.items() if k not in eligible}
    removed={r['supersedes'] for r in eligible.values() if r.get('supersedes') in eligible}
    active={k:r['value'] for k,r in eligible.items() if k not in removed and r['kind'] in ('archived_original_abstract','archived_original_table','publisher_erratum')}
    values=set(active.values())
    status='NO_EVIDENCE' if not values else 'CONFLICT' if len(values)>1 else 'CONSISTENT'
    return {'cutoff_end_of_day':cutoff,'status':status,'active':active,'superseded':sorted(removed),'excluded':blocked,
            'value':next(iter(values)) if len(values)==1 else None}
def observed_replica(id, records=R):
    r=records[id]; a=at(case['retrieved'],records)
    if a['status']!='CONSISTENT':return 'HOLD_UNRESOLVED'
    return 'STALE_VALUE_OBSERVED' if r['value']!=a['value'] else 'AGREES'
def total(v):return str(sum(Decimal(str(x)) for x in [v]+case['other_categories']))
def run():
    before, initial, corrected, now=[at(d) for d in ['2025-12-17','2025-12-18','2026-01-15','2026-12-23']]
    # Explicit historical conflict cannot be erased by current page or by a later erratum.
    tests={
      'before_issue':before['status']=='NO_EVIDENCE',
      'original_conflict':initial['status']=='CONFLICT' and initial['active']=={'A':27.1,'B':21.7},
      'later_erratum_not_available_earlier':initial['excluded']['C']=='after cutoff',
      'corrected_abstract_version_unknown_earlier':initial['excluded']['D']=='unknown version availability',
      'after_erratum':corrected['active']=={'B':21.7,'C':21.7} and corrected['superseded']==['A'] and corrected['value']==21.7,
      'stale_berkeley':observed_replica('E')=='STALE_VALUE_OBSERVED',
      'stale_openalex':observed_replica('F')=='STALE_VALUE_OBSERVED',
      'actual_rounding_check':total(27.1)=='105.5' and total(21.7)=='100.1',
      'without_erratum_abstains':at('2026-12-23',{k:r for k,r in R.items() if k!='C'})['status']=='CONFLICT',
    }
    assert all(tests.values()), tests
    # Static version-aware only for document's nominal publication date; it cannot recover old contents.
    expected=['NO_EVIDENCE','CONFLICT','CONSISTENT','CONSISTENT']
    qs=[before,initial,corrected,now]
    baseline=[{'cutoff':q['cutoff_end_of_day'],'status':'NO_EVIDENCE' if q['cutoff_end_of_day']<R['D']['work_publication_date'] else 'CONSISTENT',
               'value':None if q['cutoff_end_of_day']<R['D']['work_publication_date'] else R['D']['value']} for q in qs]
    return {'method':'manually curated version/section graph, no model; end-of-day resolution','date_status_comparison':{
      'expected':expected,'static_current_status_correct':sum(b['status']==e for b,e in zip(baseline,expected)),
      'certificate_status_correct':sum(q['status']==e for q,e in zip(qs,expected)),
      'queries':len(qs),'baseline':baseline,'limitation':'same author, selected real case, not held out; does not measure model performance'},
      'queries':[before,initial,corrected,now],
      'replicas':{k:observed_replica(k) for k in ['E','F']},
      'category_sums':{'original_abstract':total(27.1),'table_or_corrected_abstract':total(21.7)},
      'assertions':tests}
if __name__=='__main__':print(json.dumps(run(),indent=2))
