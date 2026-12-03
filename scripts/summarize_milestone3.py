"""Audit saved W2/W3 grids, summarize five seeds, and draw review figures.

Run from repo root: python scripts/summarize_milestone3.py
No training or W&B writes. Remote access is not established by this audit.
"""
from pathlib import Path
import csv
import hashlib
import itertools
import json
import math
import statistics as st
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from plot_lab2_style import apply_lab2_style,style_axes,save_figure,METHOD_COLORS,METHOD_LABELS
OUT=ROOT/'results/lab2/milestone3-review'
SEEDS=set(range(42,47))

def read(path):
    """Read UTF-8 CSV path; return row dictionaries."""
    with Path(path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def write(path,rows):
    """Write nonempty dictionary rows to path; return None."""
    with Path(path).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]), lineterminator="\n");w.writeheader();w.writerows(rows)

def grouped(rows,keys,metrics):
    """Group CSV rows by keys, require seeds 42–46; return mean/SD and run URLs."""
    buckets={}
    for r in rows:buckets.setdefault(tuple(r[k] for k in keys),[]).append(r)
    output=[]
    for key,rs in sorted(buckets.items()):
        if len(rs)!=5 or {int(r['seed']) for r in rs}!=SEEDS:raise ValueError(f'Incomplete or duplicate seed group {key}')
        if any(r['status']!='completed_online' or not r['wandb_url'].startswith('https://forge.coreweave.com/wandb/') for r in rs):raise ValueError(f'Untracked {key}')
        d=dict(zip(keys,key));d['n']=5
        for m in metrics:
            v=[float(r[m]) for r in rs]
            if not all(math.isfinite(x) for x in v):raise ValueError(f'Nonfinite {key}/{m}')
            d[m+'_mean']=st.mean(v);d[m+'_sd']=st.stdev(v)
        d['wandb_urls']=';'.join(r['wandb_url'] for r in sorted(rs,key=lambda r:int(r['seed'])))
        output.append(d)
    return output

def audit(w2,w3,tune):
    """Validate the complete saved grids and storage identity; return audit metadata."""
    workloads={('synthetic','300'),('synthetic','4096'),('synthetic','16384'),('w8a','300'),('real-sim','20958')}
    actual={(r['dataset'],r['D']) for r in w2}
    if actual!=workloads:raise ValueError(f'Unexpected workloads {actual}')
    expected={(ds,D,str(k),m,str(interval),str(seed)) for ds,D in workloads for m in ['wat','incremental','ema'] for k in ([1] if m=='ema' else [1,4,16,64,256]) for interval in [1,32] for seed in SEEDS}
    keys=[tuple(r[k] for k in ('dataset','D','K','method','predict_every','seed')) for r in w2]
    # EMA records use K=0 in some runner revisions; treat it as K-independent.
    normalized=[(ds,D,'1' if m=='ema' else k,m,interval,seed) for ds,D,k,m,interval,seed in keys]
    if len(normalized)!=len(set(normalized)) or set(normalized)!=expected:raise ValueError('W2 grid mismatch')
    for r in w2:
        if r['method']!='ema' and int(r['resident_bytes'])!=8*int(r['resident_count'])*int(r['D']):raise ValueError('Resident storage formula mismatch')
    expected={(d,l,s,m,str(seed)) for d in ['w8a','sst2'] for l in ['pac','fsol'] for s in ['natural_iid','imbalance_95_5','imbalance_99_1','class_clustered'] for m in ['base','ema','wat-standard','wat-exponential','wat-standard-vz'] for seed in SEEDS}
    keys=[tuple(r[k] for k in ('dataset','learner','scenario','method','seed')) for r in w3]
    if len(keys)!=len(set(keys)) or set(keys)!=expected:raise ValueError('W3 imbalance grid mismatch')
    for ds,l,sc,seed in itertools.product(['w8a','sst2'],['pac','fsol'],['natural_iid','imbalance_95_5','imbalance_99_1','class_clustered'],range(42,47)):
        rr=[r for r in w3 if (r['dataset'],r['learner'],r['scenario'],int(r['seed']))==(ds,l,sc,seed)]
        if len({(r['stream_sha256'],r['wandb_url'],r['n_train_stream']) for r in rr})!=1:raise ValueError('Unpaired W3 trial')
    policies=['validation_only_acc','validation_only_bal_acc','appendix_b2_ceil','appendix_b2_band_0.025']
    keys=[tuple(r[k] for k in ('dataset','learner','policy','seed')) for r in tune]
    expected=set(itertools.product(['w8a','sst2'],['pac','fsol'],policies,[str(s) for s in SEEDS]))
    if len(keys)!=len(set(keys)) or set(keys)!=expected:raise ValueError('Tuning grid mismatch')
    for r in tune:
        if abs(float(r['wat_acc'])-float(r['base_acc'])-float(r['delta_wat_minus_base_acc']))>1e-12:raise ValueError('Delta mismatch')
    return dict(w2_rows=len(w2),w2_unique_runs=len({r['wandb_url'] for r in w2}),w2_reportable_false=sum(r['reportable'].lower()=='false' for r in w2),w3_imbalance_rows=len(w3),w3_imbalance_runs=len({r['wandb_url'] for r in w3}),w3_tuning_rows=len(tune),w3_tuning_runs=len({r['wandb_url'] for r in tune}),public_access_verified=False)

def plots(a,b):
    """Draw two scaling and one imbalance figure from five-seed means/SD; return None."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    apply_lab2_style()
    for metric,title,div in [('resident_bytes','Dung lượng vector resident (MiB)',1024**2),('aggregate_s','Tổng thời gian aggregation (ms)',.001)]:
        fig,ax=plt.subplots(figsize=(8,4.8))
        for m in ['wat','incremental','ema']:
            selected=sorted([r for r in a if r['dataset']=='synthetic' and r['D']=='16384' and r['predict_every']=='1' and r['method']==m],key=lambda r:int(r['K']))
            xs=[int(r['K']) for r in selected]
            if m=='ema':
                # Repeat the same K-independent measurement for reference only.
                selected=selected*5;xs=[1,4,16,64,256]
            vals=[r[metric+'_mean']/div for r in selected];err=[r[metric+'_sd']/div for r in selected]
            ax.errorbar(xs,vals,yerr=err,marker='o',capsize=3,color=METHOD_COLORS[m],label=METHOD_LABELS[m])
        style_axes(ax,xlabel='K (EMA độc lập K)',ylabel=title,title='Synthetic D=16.384, predict_every=1')
        ax.set_xscale('log',base=4);ax.set_xticks([1,4,16,64,256],['1','4','16','64','256'])
        ax.legend(fontsize=9);fig.text(.5,.015,'5 seeds, mean ± 1 SD. Resident bytes ≠ peak RSS. Timing có bật tracemalloc.',ha='center',fontsize=8)
        fig.tight_layout(rect=(0,.04,1,1));save_figure(fig,OUT/('w2-'+metric));plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(10,4.8),sharey=True)
    for ax,l in zip(axes,['pac','fsol']):
        cats=['natural_iid','imbalance_95_5','imbalance_99_1'];x=np.arange(3)
        for i,m in enumerate(['base','wat-standard','wat-standard-vz']):
            rr=[next(r for r in b if (r['dataset'],r['learner'],r['scenario'],r['method'])==('sst2',l,cat,m)) for cat in cats]
            ax.bar(x+(i-1)*.23,[r['final_minority_recall_mean']*100 for r in rr],.23,yerr=[r['final_minority_recall_sd']*100 for r in rr],capsize=3,color=METHOD_COLORS[m],label=METHOD_LABELS[m],zorder=3)
        ax.set_xticks(x,['Tự nhiên','95:5','99:1']);ax.set_ylim(0,100)
        style_axes(ax,title=l.upper(),ylabel='Minority recall trên test (%)' if l=='pac' else None)
    h,labels=axes[0].get_legend_handles_labels();fig.legend(h,labels,loc='lower center',bbox_to_anchor=(.5,.04),ncol=3,frameon=False)
    fig.subplots_adjust(bottom=.24,wspace=.1)
    fig.text(.5,.012,'SST2, thay tỷ lệ lớp train, test giữ nguyên. 5 seeds, mean ± 1 SD.',ha='center',fontsize=9)
    save_figure(fig,OUT/'w3-minority-recall');plt.close(fig)

def main():
    """Read existing results, audit, export tables/plots and source hashes; return None."""
    OUT.mkdir(parents=True,exist_ok=True)
    paths=['results/lab2/scaling-online/scaling_summary.csv','results/lab2/imbalance-online/imbalance_summary.csv','results/lab2/imbalance-online/tuning_comparison.csv']
    w2,w3,tune=[read(ROOT/p) for p in paths]
    report=audit(w2,w3,tune)
    a=grouped(w2,['dataset','D','K','method','predict_every'],['resident_bytes','accumulator_bytes','aggregate_s','inference_s','update_s','wall_s','traced_peak_bytes','rss_peak_bytes'])
    b=grouped(w3,['dataset','learner','scenario','method'],['final_accuracy','final_balanced_accuracy','final_minority_recall','final_sparsity','n_train_stream'])
    c=grouped(tune,['dataset','learner','policy'],['base_acc','wat_acc','delta_wat_minus_base_acc','delta_wat_minus_base_bal_acc','delta_wat_minus_base_min_recall'])
    write(OUT/'w2-grouped.csv',a);write(OUT/'w3-grouped.csv',b);write(OUT/'tuning-grouped.csv',c)
    report['source_sha256']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    report['notes']=['Online status is supplied metadata, not an anonymous access check','reportable=False preserved, not silently promoted','timing contains tracemalloc overhead','resampling changes training sample counts across W3 scenarios']
    (OUT/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    plots(a,b)
    for svg in OUT.glob('*.svg'):
        svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines()) + '\n', encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
