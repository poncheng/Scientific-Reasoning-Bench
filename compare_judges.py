"""Offline comparison of two judge runs on identical candidate answers. No API calls."""
import argparse, csv, json, hashlib
from pathlib import Path
from collections import Counter

FIELDS = ('key_issue_detected','reasoning_1','reasoning_2','overclaim')


def read_csv(path, keys):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    out = {tuple(r[k] for k in keys): r for r in rows}
    if not rows or len(out) != len(rows):
        raise ValueError(f'Empty file or duplicate keys: {path}')
    return out


def agreement(a, b):
    n = len(a)
    observed = sum(x == y for x,y in zip(a,b))/n
    ca, cb = Counter(a), Counter(b)
    expected = sum(ca[k]*cb[k] for k in ca.keys() | cb.keys())/n**2
    return {'n': n, 'exact_agreement': observed,
            'cohens_kappa': (observed-expected)/(1-expected) if expected != 1 else None,
            'mae': sum(abs(x-y) for x,y in zip(a,b))/n if all(isinstance(x,int) for x in a+b) else None}


def scores(row, prefix=''):
    d = {k:int(row[prefix+k]) for k in FIELDS[:3]}
    d['overclaim'] = row[prefix+'overclaim']
    if any(v not in (0,1) for k,v in d.items() if k != 'overclaim') or d['overclaim'] not in ('Yes','No','Not Assessable'):
        raise ValueError('Invalid judge score')
    return d


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline', default='results/v2-formal-02/per_item.csv')
    p.add_argument('--updated', default='results/v2-formal-02-judge-v2/per_item.csv')
    p.add_argument('--reference', default='calibration/v2_ai_reference_scores.csv')
    p.add_argument('--adjudications', default='calibration/v2_human_adjudications.jsonl')
    p.add_argument('--output', default='results/judge_comparison.json')
    args = p.parse_args()
    a = read_csv(args.baseline, ('model_name','task_id'))
    b = read_csv(args.updated, ('model_name','task_id'))
    rr = read_csv(args.reference, ('model','question'))
    if a.keys() != b.keys() or a.keys() != rr.keys():
        raise ValueError('Baseline, updated and reference case sets differ')
    for key in a:
        x,y = a[key],b[key]
        if x['grading_status'] != 'ok' or y['grading_status'] != 'ok':
            raise ValueError(f'Incomplete grading: {key}; do not silently drop failures')
        for field in ('model','pair_id','gold_verdict','verdict','verdict_score','answer'):
            if x[field] != y[field]:
                raise ValueError(f'Candidate data changed: {key} {field}')
        if x['verdict_score'] not in ('0','1') or int(x['verdict_score']) != int(x['verdict']==x['gold_verdict']):
            raise ValueError(f'Invalid verdict score: {key}')
        for row in (x,y):
            s = scores(row)
            if int(row['rubric_score']) != int(row['verdict_score']) + sum(s[k] for k in FIELDS[:3]):
                raise ValueError(f'Invalid rubric total: {key}')
    ref = {k:scores(r,'ai_') for k,r in rr.items()}
    aa,bb = ({k:scores(r) for k,r in run.items()} for run in (a,b))
    adjudications = [json.loads(line) for line in Path(args.adjudications).read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    human = {}
    for h in adjudications:
        _,model,task = h['case_id'].rsplit(':',2)
        k,field = (model,task),h['dimension']
        value = h['human_adjudicated_score']
        if k not in ref or field not in FIELDS or (k,field) in human:
            raise ValueError(f'Invalid or duplicate adjudication: {h}')
        if aa[k][field] != h['baseline_judge_score'] or ref[k][field] != h['chatgpt_score']:
            raise ValueError(f'Adjudication provenance mismatch: {k}, {field}')
        if value not in ((0,1) if field != 'overclaim' else ('Yes','No','Not Assessable')):
            raise ValueError('Invalid human adjudication')
        human[k,field] = value
        ref[k][field] = value
    n = len(a)
    def summarize(run):
        metrics = {f:agreement([run[k][f] for k in a],[ref[k][f] for k in a]) for f in FIELDS}
        mismatches = [{'model':k[0],'task_id':k[1],'dimension':f,'score':run[k][f],'reference':ref[k][f]} for k in a for f in FIELDS if run[k][f] != ref[k][f]]
        total = sum(int(a[k]['verdict_score']) + sum(run[k][f] for f in FIELDS[:3]) for k in a)
        errors = Counter('judgment_failure' if run[k]['key_issue_detected']==1 else 'detection_failure' for k in a if a[k]['verdict_score']=='0')
        return {'per_dimension':metrics,'overall_agreement':1-len(mismatches)/(n*len(FIELDS)),
                'exact_case_agreement':sum(run[k]==ref[k] for k in a)/n,
                'human_adjudication_matches':sum(run[k][f]==v for (k,f),v in human.items()),
                'human_adjudication_total':len(human),'rubric_points':total,'rubric_possible':4*n,
                'error_counts_wrong_verdicts':dict(errors),'mismatches':mismatches}
    old,new = summarize(aa),summarize(bb)
    repaired = [{'model':k[0],'task_id':k[1],'dimension':f} for k in a for f in FIELDS if aa[k][f]!=ref[k][f] and bb[k][f]==ref[k][f]]
    regressions = [{'model':k[0],'task_id':k[1],'dimension':f} for k in a for f in FIELDS if aa[k][f]==ref[k][f] and bb[k][f]!=ref[k][f]]
    output = {'reference_type':'AI-assisted reference with targeted human adjudication; not independent human ground truth',
              'scope':'Internal regression on development-exposed answers; no external validation',
              'case_count':n,'identical_candidate_answers_verified':True,
              'verdict_correct':sum(int(x['verdict_score']) for x in a.values()),
              'input_sha256':{k:hashlib.sha256(Path(getattr(args,k)).read_bytes()).hexdigest() for k in ('baseline','updated','reference','adjudications')},
              'baseline':old,'updated':new,'repaired_items':repaired,'new_disagreements':regressions}
    out = Path(args.output)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',encoding='utf-8') as f:
        json.dump(output,f,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps({k:output[k] for k in ('case_count','verdict_correct','baseline','updated','repaired_items','new_disagreements')},ensure_ascii=False,indent=2))
    print(f'Saved {out}')


if __name__ == '__main__':
    main()
