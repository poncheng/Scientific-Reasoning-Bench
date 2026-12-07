"""Generate the five publication-style benchmark figures from verified local results.
Run from project root: python plot_results.py
No API calls. Requires matplotlib.
"""
import argparse
import csv
import hashlib
import json
import math
from statistics import mean, median
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

BLUE, GREEN, RED, GRAY, GOLD = '#365D83', '#328475', '#BA6257', '#A9B3BD', '#C79544'
NAMES = {'deepseek':'DeepSeek','glm':'GLM','kimi':'Kimi','minimax':'MiniMax','doubao':'Doubao'}


def read_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    by_key = {(r['model_name'], r['task_id']): r for r in rows}
    if not rows or len(by_key) != len(rows) or any(r['grading_status'] != 'ok' for r in rows):
        raise ValueError(f'Incomplete grading or duplicate records: {path}')
    return by_key


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(fig, out, name):
    fig.savefig(out / (name + '.png'), dpi=220, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('Saved:', out / (name + '.png'))


def style(ax):
    ax.spines[['top','right']].set_visible(False)
    ax.set_axisbelow(True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline', type=Path, default=Path('results/v2-formal-02/per_item.csv'))
    p.add_argument('--updated', type=Path, default=Path('results/v2-formal-02-judge-v2/per_item.csv'))
    p.add_argument('--formal', type=Path, default=Path('results/public-formal-v3/per_item.csv'), help='Current live run for figures 1–3; figures 4–5 use archived judge comparison.')
    p.add_argument('--comparison', type=Path, default=Path('results/judge_comparison.json'))
    p.add_argument('--output', type=Path, default=Path('docs/figures'))
    a = p.parse_args()
    report = json.loads(a.comparison.read_text(encoding='utf-8-sig'))
    if not report['identical_candidate_answers_verified']:
        raise ValueError('Candidate answer identity has not been verified.')
    for key, path in [('baseline', a.baseline), ('updated', a.updated)]:
        if sha(path) != report['input_sha256'][key]:
            raise ValueError(f'{key} CSV differs from comparison input; rerun compare_judges.py.')
    old, new = read_rows(a.baseline), read_rows(a.updated)
    if old.keys() != new.keys() or len(new) != report['case_count']:
        raise ValueError('Case set does not match the comparison report.')
    for k, r in new.items():
        for field in ('model', 'pair_id', 'gold_verdict', 'verdict', 'verdict_score', 'answer', 'latency'):
            if old[k][field] != r[field]:
                raise ValueError(f'Historical candidate changed: {k}, {field}')
    historical = new
    if sum(int(r['verdict_score']) for r in historical.values()) != report['verdict_correct']:
        raise ValueError('Historical verdict count differs from comparison report.')
    new = read_rows(a.formal)
    names = {m: NAMES.get(m,m) for m,_ in new}
    for r in new.values():
        if r['model_name']=='kimi' and r['model']=='kimi-k3.1-pro':
            names['kimi'] = 'Kimi K3.1 Pro'
    groups = defaultdict(dict)
    for k, r in new.items():
        gold, verdict = r['gold_verdict'], r['verdict']
        if gold not in ('Supported','Insufficient') or verdict not in ('Supported','Insufficient') or int(r['verdict_score']) != int(gold == verdict):
            raise ValueError(f'Invalid verdict: {k}')
        pair = groups[(r['model_name'], r['pair_id'])]
        if gold in pair:
            raise ValueError(f'Duplicate pair member: {k}')
        pair[gold] = int(r['verdict_score'])
    if any(set(g) != {'Supported','Insufficient'} for g in groups.values()):
        raise ValueError('Expected one Supported and one Insufficient answer per pair.')
    models = sorted({m for m, _ in groups})
    pairs = sorted({p for _, p in groups})
    if set(groups) != {(m,p) for m in models for p in pairs}:
        raise ValueError('Incomplete model-by-pair grid.')
    n_pairs = len(pairs)
    metrics = {m: [100*sum(all(groups[m,p].values()) for p in pairs)/n_pairs,
                   100*sum(groups[m,p]['Insufficient'] for p in pairs)/n_pairs,
                   100*sum(groups[m,p]['Supported'] for p in pairs)/n_pairs] for m in models}
    models.sort(key=lambda m: -metrics[m][0])
    out = a.output
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':14,
                         'axes.labelsize':10,'axes.titleweight':'bold','figure.facecolor':'white'})

    # Figure 1: paired performance and its challenge/control components.
    fig, ax = plt.subplots(figsize=(9,5.3))
    y = list(range(len(models)))
    for i, (label, color) in enumerate(zip(['Pair accuracy','Insufficient (challenge)','Supported (control)'],[BLUE,GREEN,GRAY])):
        bars = ax.barh([v+(i-1)*.24 for v in y],[metrics[m][i] for m in models],height=.22,color=color,label=label)
        ax.bar_label(bars, fmt='%.0f%%', padding=3, fontsize=9)
    ax.set_yticks(y,[names.get(m,m) for m in models]); ax.invert_yaxis()
    ax.set_xlim(0,116); ax.set_xticks(range(0,101,20)); ax.set_xlabel('Accuracy (%)')
    ax.grid(axis='x',alpha=.18); style(ax)
    ax.set_title('Paired evidence evaluation',loc='left',pad=12)
    fig.legend(loc='lower left', bbox_to_anchor=(.20,.095),ncol=3,frameon=False,fontsize=9,borderaxespad=0)
    fig.text(.125,.01,f'{n_pairs} matched pairs per model. Pair pass requires both verdicts to be correct.',fontsize=9,color='#52606D')
    fig.subplots_adjust(bottom=.30,left=.20); save(fig,out,'01_model_performance')

    # Figure 2: joint pass/fail matrix.
    fig, ax = plt.subplots(figsize=(8.3,4.5))
    matrix = [[int(all(groups[m,p].values())) for p in pairs] for m in models]
    ax.imshow(matrix,cmap=ListedColormap([RED,GREEN]),vmin=0,vmax=1,aspect='auto')
    ax.set_xticks(range(len(pairs)),pairs); ax.set_yticks(range(len(models)),[names.get(m,m) for m in models])
    ax.tick_params(length=0)
    ax.set_xticks([i-.5 for i in range(1,len(pairs))],minor=True)
    ax.set_yticks([i-.5 for i in range(1,len(models))],minor=True)
    ax.grid(which='minor',color='white',linewidth=2); ax.tick_params(which='minor',length=0)
    for i,row in enumerate(matrix):
        for j,v in enumerate(row): ax.text(j,i,'PASS' if v else 'FAIL',ha='center',va='center',color='white',weight='bold',fontsize=9)
        ax.text(len(pairs)-.42,i,f'  {sum(row)}/{n_pairs}',va='center',clip_on=False,weight='bold')
    ax.set_title('Pair-level performance',loc='left',pad=14)
    for s in ax.spines.values(): s.set_visible(False)
    fig.text(.125,.025,'Pass = both challenge and matched control classified correctly.',fontsize=9,color='#52606D')
    fig.subplots_adjust(bottom=.16,right=.87,left=.22); save(fig,out,'02_pair_heatmap')

    # Figure 3: full-response latency, not judge time or token throughput.
    latencies = defaultdict(list)
    for k, r in new.items():
        seconds = float(r['latency'])
        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError(f'Invalid response latency: {k}')
        latencies[r['model_name']].append(seconds)
    speed_order = sorted(models, key=lambda m: mean(latencies[m]))
    averages = [mean(latencies[m]) for m in speed_order]
    medians = [median(latencies[m]) for m in speed_order]
    fig, ax = plt.subplots(figsize=(8.6,5.2))
    y = list(range(len(speed_order)))
    for i, (values, color, label) in enumerate([(averages, BLUE, 'Mean'), (medians, GRAY, 'Median')]):
        bars = ax.barh([j+(i-.5)*.30 for j in y], values, height=.27, color=color, label=label)
        ax.bar_label(bars, labels=[f'{v:.1f} s' for v in values], padding=4, fontsize=9)
    ax.set_yticks(y, [names.get(m,m) for m in speed_order]); ax.invert_yaxis()
    ax.set_xlim(0, max(max(averages),max(medians),1)*1.22)
    ax.set_xlabel('Full-response latency (seconds; lower is better)')
    ax.grid(axis='x', alpha=.18); style(ax)
    ax.set_title('Model response latency', loc='left', pad=12)
    fig.legend(loc='lower left', bbox_to_anchor=(.19,.135), ncol=2, frameon=False, borderaxespad=0)
    n_text = f'{len(next(iter(latencies.values())))} responses per model' if len({len(v) for v in latencies.values()}) == 1 else f'{len(new)} responses in total'
    fig.text(.125,.065,f'{n_text}; recorded during the selected live API run, excluding judge calls.',fontsize=9)
    fig.text(.125,.02,'Latency includes API/network overhead and generation; not time to first token or tokens per second.',fontsize=8.5,color='#52606D')
    fig.subplots_adjust(bottom=.33,left=.19); save(fig,out,'03_response_latency')

    # Figure 4: agreement against the hybrid reference, not human accuracy.
    fields=['key_issue_detected','reasoning_1','reasoning_2','overclaim']
    labels=['Critical evidence','Reasoning 1','Reasoning 2','Overclaim','Overall']
    vals=[]
    for version in ('baseline','updated'):
        r=report[version]; vals.append([100*r['per_dimension'][f]['exact_agreement'] for f in fields]+[100*r['overall_agreement']])
    fig,ax=plt.subplots(figsize=(9,5.4))
    for i,(v,color,label) in enumerate(zip(vals,[GRAY,BLUE],['Judge V1','Judge V2'])):
        bars=ax.barh([j+(i-.5)*.30 for j in range(5)],v,height=.27,color=color,label=label)
        ax.bar_label(bars,labels=[f'{x:g}%' for x in v],padding=3,fontsize=9)
    ax.set_yticks(range(5),labels); ax.invert_yaxis(); ax.set_xlim(0,116); ax.set_xticks(range(0,101,20))
    ax.set_xlabel('Agreement with hybrid reference (%)'); ax.grid(axis='x',alpha=.18); style(ax)
    ax.set_title('Judge prompt optimization (historical)',loc='left',pad=12)
    fig.legend(loc='lower left',bbox_to_anchor=(.23,.135),ncol=2,frameon=False,borderaxespad=0)
    b,u=report['baseline'],report['updated']; k1=b['per_dimension']['key_issue_detected']['cohens_kappa']; k2=u['per_dimension']['key_issue_detected']['cohens_kappa']
    fmt=lambda x: 'N/A' if x is None else f'{x:.3f}'
    fig.text(.125,.065,f"Human-adjudicated items matched: {b['human_adjudication_matches']}/{b['human_adjudication_total']} → {u['human_adjudication_matches']}/{u['human_adjudication_total']}; critical evidence κ: {fmt(k1)} → {fmt(k2)}",fontsize=9)
    fig.text(.125,.015,'AI-assisted reference with targeted human adjudication; internal regression, not independent validation.',fontsize=8.5,color='#52606D')
    fig.subplots_adjust(bottom=.33,left=.23); save(fig,out,'04_judge_optimization')

    # Figure 5: change in label distribution on the same wrong verdicts.
    fig,ax=plt.subplots(figsize=(8.6,3.6))
    for i,version in enumerate(('baseline','updated')):
        c=report[version]['error_counts_wrong_verdicts']; d=c.get('detection_failure',0); j=c.get('judgment_failure',0); total=d+j
        if total != len(historical)-report['verdict_correct'] or total==0:
            raise ValueError('Unexpected wrong-verdict error counts.')
        left=0
        for value,color in [(d,BLUE),(j,GOLD)]:
            w=100*value/total
            ax.barh(i,w,left=left,height=.48,color=color)
            if w: ax.text(left+w/2,i,f'{value}/{total}\n{w:.1f}%',ha='center',va='center',color='white',weight='bold')
            left+=w
    ax.set_yticks([0,1],['Judge V1','Judge V2']); ax.invert_yaxis(); ax.set_xlim(0,100); ax.set_xticks(range(0,101,20)); style(ax)
    ax.set_xlabel('Share of wrong verdicts (%)')
    ax.set_title('Historical judge revision: error attribution',loc='left',pad=12)
    fig.legend(handles=[Patch(color=BLUE,label='Detection failure'),Patch(color=GOLD,label='Judgment failure')],loc='lower left',bbox_to_anchor=(.17,.09),ncol=2,frameon=False,borderaxespad=0)
    fig.text(.125,.015,'Archived answers only; changes reflect rubric-based error labels, not model learning.',fontsize=9,color='#52606D')
    fig.subplots_adjust(bottom=.37,left=.17); save(fig,out,'05_error_attribution')
    print(f'Done: {len(new)} answers, {len(groups)} model–pair instances. No API calls.')

if __name__ == '__main__':
    main()
