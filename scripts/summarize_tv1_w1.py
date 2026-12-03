"""Validate saved W1 coverage and create TV1 tables and figures without training.

Usage: python scripts/summarize_tv1_w1.py
This checks local CSV provenance, not remote W&B access or experiment correctness.
"""
import csv
import hashlib
import itertools
import json
from pathlib import Path
from statistics import mean, stdev
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from plot_lab2_style import apply_lab2_style, style_axes, save_figure, METHOD_COLORS, METHOD_LABELS

DATASETS = ('synthetic', 'w8a', 'sst2')
LEARNERS = ('pac', 'fsol')
SCENARIOS = ('none', 'abrupt', 'gradual')
METHODS = ('base', 'ema', 'moving-average', 'wat-standard', 'wat-exponential')
SEEDS = tuple(range(42, 47))
FIELDS = ('dataset', 'learner', 'scenario', 'method', 'seed')


def read_csv(path):
    """Read UTF-8 CSV at path; return a list of row dictionaries."""
    with Path(path).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows):
    """Write nonempty dictionary rows to path; return None."""
    with Path(path).open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def validate(rows, index):
    """Require exact W1 grid and matching run index; return validation metadata.

    Parameters: summary rows and team-wide run-index rows.
    Returns: counts and explicit limits of these local checks. Raises on gaps.
    """
    expected = set(itertools.product(DATASETS, LEARNERS, SCENARIOS, METHODS, SEEDS))
    keys = [tuple(int(r[f]) if f == 'seed' else r[f] for f in FIELDS) for r in rows]
    if len(keys) != len(set(keys)) or set(keys) != expected:
        raise ValueError('W1 coverage is incomplete, duplicated, or has unexpected configurations')
    lookup = {(r['dataset'], r['learner'], r['scenario'], r['variant'], int(r['seed'])): r
              for r in index if r['weakness'] == 'W1-drift' and r['suite'] == 'drift-online'}
    trials = {}
    for key, row in zip(keys, rows):
        url = urlparse(row['wandb_url'])
        if row['status'] != 'completed_online' or url.scheme != 'https' or not url.path.endswith('/runs/' + url.path.rsplit('/', 1)[-1]):
            raise ValueError(f'Invalid online record: {key}')
        if url.netloc not in ('forge.coreweave.com', 'wandb.ai') or '/wrs-reproduction-group8/runs/' not in url.path:
            raise ValueError(f'Unexpected project URL: {key}')
        idx = lookup.get(key)
        if not idx or idx['wandb_url'] != row['wandb_url'] or idx['status'] != row['status'] or abs(float(idx['primary_value']) - float(row['post_balanced_accuracy'])) > 1e-12:
            raise ValueError(f'Run-index mismatch: {key}')
        for f in ('pre_balanced_accuracy', 'post_balanced_accuracy', 'accuracy'):
            if not 0 <= float(row[f]) <= 1:
                raise ValueError(f'Out-of-range metric: {key}, {f}')
        if row['recovery_metric'] != 'balanced_accuracy':
            raise ValueError('Recovery metric differs across rows')
        trial_key = (row['dataset'], row['learner'], row['scenario'], row['seed'])
        trials.setdefault(trial_key, set()).add((row['wandb_url'], row['stream_sha256'], row['drift_start'], row['drift_end']))
    if len(trials) != 90 or any(len(v) != 1 for v in trials.values()):
        raise ValueError('Methods within a trial do not share stream and run')
    urls = {r['wandb_url'] for r in rows}
    if len(urls) != 90:
        raise ValueError('Expected 90 distinct paired runs')
    for ds, scenario, seed in itertools.product(DATASETS, SCENARIOS, SEEDS):
        paired = [r for r in rows if (r['dataset'], r['scenario'], int(r['seed'])) == (ds, scenario, seed)]
        if len({r['stream_sha256'] for r in paired}) != 1:
            raise ValueError('Learners evaluated on different streams')
    return dict(rows=len(rows), paired_runs=len(urls), seeds=list(SEEDS),
                coverage='3 datasets x 2 learners x 3 scenarios x 5 seeds; 5 methods/run',
                online_status='copied from saved CSV, not independently queried',
                remote_access_verified=False, local_index_consistent=True)


def group_rows(rows):
    """Aggregate five seed metrics per configuration; return all 90 group rows."""
    grouped = []
    for ds, learner, scenario, method in itertools.product(DATASETS, LEARNERS, SCENARIOS, METHODS):
        rr = sorted([r for r in rows if (r['dataset'], r['learner'], r['scenario'], r['method']) == (ds, learner, scenario, method)], key=lambda r: int(r['seed']))
        entry = dict(dataset=ds, learner=learner, scenario=scenario, method=method, n=len(rr))
        for metric in ('pre_balanced_accuracy', 'post_balanced_accuracy', 'accuracy'):
            values = [100 * float(r[metric]) for r in rr]
            entry[metric + '_mean_pct'] = mean(values)
            entry[metric + '_sd_pp'] = stdev(values)
        applicable = [r for r in rr if r['recovery_applicable'].lower() == 'true']
        entry.update(recovery_applicable_n=len(applicable),
                     recovered_n=sum(r['recovery_censored'].lower() == 'false' for r in applicable),
                     observation_samples=rr[0]['recovery_observation_samples'],
                     wandb_urls=';'.join(r['wandb_url'] for r in rr))
        grouped.append(entry)
    return grouped


def plot_groups(groups, output):
    """Draw two figures from whole-segment metrics; return output stems.

    Parameters: grouped five-seed statistics and destination directory.
    Returns: figure stems. Error bars are sample SD, not confidence intervals.
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    apply_lab2_style(base_size=10.5)
    panels = [
        ('w1-synthetic-control-drift', 'synthetic', SCENARIOS,
         ('Không drift', 'Đột ngột', 'Từ từ')),
        ('w1-real-abrupt', None, ('w8a', 'sst2'), ('w8a', 'SST2')),
    ]
    stems = []
    for name, fixed_ds, cats, labels in panels:
        fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.6), sharey=True)
        for ax, learner in zip(axes, LEARNERS):
            x = np.arange(len(cats)); width = .15
            for i, method in enumerate(METHODS):
                selected = []
                for cat in cats:
                    ds, scenario = (fixed_ds, cat) if fixed_ds else (cat, 'abrupt')
                    selected.append(next(r for r in groups if (r['dataset'], r['learner'], r['scenario'], r['method']) == (ds, learner, scenario, method)))
                ax.bar(x + (i - 2)*width,
                       [r['post_balanced_accuracy_mean_pct'] for r in selected], width,
                       yerr=[r['post_balanced_accuracy_sd_pp'] for r in selected],
                       capsize=2.3, color=METHOD_COLORS[method], label=METHOD_LABELS[method],
                       error_kw={'elinewidth': .8}, zorder=3)
            ax.set_xticks(x, labels)
            ax.set_ylim(0, 105)
            style_axes(ax, title=learner.upper(), grid_axis='y')
            ax.axhline(50, color='#546B7C', linestyle=':', linewidth=.8)
        axes[0].set_ylabel('Balanced accuracy sau drift (%)')
        if fixed_ds:
            axes[0].set_ylabel('Balanced accuracy đoạn sau (%)')
        handles, legend_labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, legend_labels, loc='lower center', ncol=3, bbox_to_anchor=(.5, .04), frameon=False)
        fig.text(.5, .012, '6.000 mẫu • 5 seeds (42–46) • trung bình ± 1 SD • toàn đoạn, không phải cửa sổ cuối', ha='center', fontsize=8)
        fig.subplots_adjust(left=.085, right=.985, top=.9, bottom=.27, wspace=.12)
        stem = output / name
        save_figure(fig, stem, dpi=300)
        plt.close(fig)
        stems.append(name)
    return stems


def main():
    """Validate input CSVs, write audit and tables, and export two original figures."""
    source = ROOT / 'results/lab2/drift-online/drift_summary.csv'
    output = ROOT / 'results/lab2/tv1-w1-review'
    output.mkdir(parents=True, exist_ok=True)
    rows = read_csv(source)
    report = validate(rows, read_csv(ROOT / 'results/lab2/run-index.csv'))
    report['source_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
    report['uncertainty'] = 'sample standard deviation across five seeds (ddof=1)'
    groups = group_rows(rows)
    write_csv(output / 'grouped.csv', groups)
    url_rows = []
    for r in rows:
        if r['method'] == 'base':
            url_rows.append({k: r[k] for k in ('dataset', 'learner', 'scenario', 'seed', 'wandb_url', 'stream_sha256', 'status')})
    write_csv(output / 'w1-run-links.csv', url_rows)
    report['figures'] = plot_groups(groups, output)
    (output / 'validation.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    for svg in output.glob('*.svg'):
        svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines()) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
