"""Aggregate W2 long-form CSV and plot measured allocation/aggregation (SVG + 300dpi PNG)."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import statistics


def summarize(source, output, development=False):
    """Validate seed uniqueness and URLs; write group statistics and two plots.

    Parameters: source CSV, new output directory, development permits smoke only.
    Returns number of groups. Full evidence requires exactly seeds 42–46 per group.
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    groups=defaultdict(list)
    with Path(source).open(encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f))
    if not rows:
        raise ValueError('No measured rows')
    for row in rows:
        if not development and (row['status']!='completed_online' or not row['wandb_url'].startswith('https://')):
            raise ValueError('Untracked/development rows cannot form final evidence')
        key=tuple(row[k] for k in ('dataset','D','K','method','predict_every'))
        if any(r['seed']==row['seed'] for r in groups[key]):
            raise ValueError('Duplicate seed')
        groups[key].append(row)
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    summaries=[]
    metrics=('wall_s','aggregate_s','inference_s','traced_peak_bytes','rss_peak_bytes','resident_bytes','accumulator_bytes')
    for key,items in groups.items():
        if not development and {int(r['seed']) for r in items}!={42,43,44,45,46}:
            raise ValueError('Expected seeds 42–46')
        entry=dict(zip(('dataset','D','K','method','predict_every'),key),n_trials=len(items),development=development)
        for metric in metrics:
            values=[float(r[metric]) for r in items]
            entry[metric+'_mean']=statistics.mean(values)
            entry[metric+'_sd']=statistics.stdev(values) if len(values)>1 else 0.
        summaries.append(entry)
    with (output/'grouped.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(summaries[0]));w.writeheader();w.writerows(summaries)
    for metric,title in [('resident_bytes','Resident vector storage (MiB)'),('aggregate_s','Aggregate wall time (ms)')]:
        fig,ax=plt.subplots(figsize=(10,5))
        for (dataset,D,interval,method) in sorted({(r['dataset'],r['D'],r['predict_every'],r['method']) for r in summaries}):
            selected=sorted([r for r in summaries if (r['dataset'],r['D'],r['predict_every'],r['method'])==(dataset,D,interval,method)],key=lambda r:int(r['K']))
            divisor=1024**2 if metric=='resident_bytes' else .001
            ax.errorbar([int(r['K']) for r in selected],[r[metric+'_mean']/divisor for r in selected],
                        yerr=[r[metric+'_sd']/divisor for r in selected],marker='o',capsize=3,
                        label=f'{dataset} D={D}, every={interval}, {method}')
        ax.set(xlabel='K (EMA is K-independent)',ylabel=title,title=('DEVELOPMENT — ' if development else '')+title)
        ax.legend(fontsize=7);ax.grid(alpha=.2);fig.tight_layout()
        fig.savefig(output/(metric+'.svg'));fig.savefig(output/(metric+'.png'),dpi=300);plt.close(fig)
    return len(groups)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('--output',required=True)
    p.add_argument('--development',action='store_true');a=p.parse_args();summarize(a.source,a.output,a.development)
