"""Build unified Lab 2 run index (results/lab2/run-index.csv) across W1, W2, and W3 outputs."""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LAB2_DIR = ROOT / 'results' / 'lab2'
FIELDNAMES = [
    'weakness',
    'suite',
    'dataset',
    'learner',
    'scenario',
    'variant',
    'seed',
    'status',
    'wandb_url',
    'tags',
    'path',
    'primary_metric',
    'primary_value',
    'secondary_metric',
    'secondary_value',
]


def _read_csv(path):
    """Read CSV rows as list of dicts."""
    with Path(path).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def _rel(path):
    """Return POSIX relative path from repo root when inside ROOT."""
    p = Path(path)
    return p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else p.as_posix()


def collect_lab2_rows(lab2_dir=DEFAULT_LAB2_DIR):
    """Scan results/lab2 subdirectories for W1, W2, and W3 summaries without fabricating online status."""
    base = Path(lab2_dir)
    if not base.is_dir():
        return []
    rows = []
    for run_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        dir_rel = _rel(run_dir)
        drift_csv = run_dir / 'drift_summary.csv'
        if drift_csv.is_file():
            for r in _read_csv(drift_csv):
                status = r.get('status', 'development_local')
                url = r.get('wandb_url', '') if status == 'completed_online' else ''
                rows.append({
                    'weakness': 'W1-drift',
                    'suite': run_dir.name,
                    'dataset': r.get('dataset', ''),
                    'learner': r.get('learner', ''),
                    'scenario': r.get('scenario', ''),
                    'variant': r.get('method', ''),
                    'seed': r.get('seed', ''),
                    'status': status,
                    'wandb_url': url,
                    'tags': f"lab2-empirical-demo;weakness-drift;{r.get('dataset', '')}",
                    'path': dir_rel,
                    'primary_metric': 'post_balanced_accuracy',
                    'primary_value': r.get('post_balanced_accuracy', ''),
                    'secondary_metric': 'accuracy',
                    'secondary_value': r.get('accuracy', ''),
                })

        scaling_csv = run_dir / 'scaling_summary.csv'
        if scaling_csv.is_file():
            for r in _read_csv(scaling_csv):
                status = r.get('status', 'development_local')
                url = r.get('wandb_url', '') if status == 'completed_online' else ''
                variant = f"{r.get('method', '')}_K{r.get('K', '')}_D{r.get('D', '')}_every{r.get('predict_every', '')}"
                rows.append({
                    'weakness': 'W2-scaling',
                    'suite': run_dir.name,
                    'dataset': r.get('dataset', ''),
                    'learner': 'pac',
                    'scenario': f"every_{r.get('predict_every', '')}",
                    'variant': variant,
                    'seed': r.get('seed', ''),
                    'status': status,
                    'wandb_url': url,
                    'tags': 'lab2-empirical-demo;weakness-scaling',
                    'path': dir_rel,
                    'primary_metric': 'traced_peak_bytes',
                    'primary_value': r.get('traced_peak_bytes', ''),
                    'secondary_metric': 'wall_s',
                    'secondary_value': r.get('wall_s', ''),
                })

        imbalance_csv = run_dir / 'imbalance_summary.csv'
        if imbalance_csv.is_file():
            for r in _read_csv(imbalance_csv):
                status = r.get('status', 'development_local')
                url = r.get('wandb_url', '') if status == 'completed_online' else ''
                rows.append({
                    'weakness': 'W3-imbalance',
                    'suite': f"{run_dir.name}/imbalance",
                    'dataset': r.get('dataset', ''),
                    'learner': r.get('learner', ''),
                    'scenario': r.get('scenario', ''),
                    'variant': r.get('method', ''),
                    'seed': r.get('seed', ''),
                    'status': status,
                    'wandb_url': url,
                    'tags': r.get('tags', 'lab2-empirical-demo;weakness-imbalance'),
                    'path': r.get('path', dir_rel),
                    'primary_metric': 'final_balanced_accuracy',
                    'primary_value': r.get('final_balanced_accuracy', ''),
                    'secondary_metric': 'final_minority_recall',
                    'secondary_value': r.get('final_minority_recall', ''),
                })

        tuning_csv = run_dir / 'tuning_comparison.csv'
        if tuning_csv.is_file():
            for r in _read_csv(tuning_csv):
                status = r.get('status', 'development_local')
                url = r.get('wandb_url', '') if status == 'completed_online' else ''
                rows.append({
                    'weakness': 'W3-imbalance',
                    'suite': f"{run_dir.name}/tuning_control",
                    'dataset': r.get('dataset', ''),
                    'learner': r.get('learner', ''),
                    'scenario': r.get('policy', ''),
                    'variant': 'wat-standard_vs_base',
                    'seed': r.get('seed', ''),
                    'status': status,
                    'wandb_url': url,
                    'tags': r.get('tags', 'lab2-empirical-demo;weakness-imbalance;tuning-control'),
                    'path': r.get('path', dir_rel),
                    'primary_metric': 'wat_bal_acc',
                    'primary_value': r.get('wat_bal_acc', ''),
                    'secondary_metric': 'delta_wat_minus_base_bal_acc',
                    'secondary_value': r.get('delta_wat_minus_base_bal_acc', ''),
                })
    return rows


def build_index(lab2_dir=DEFAULT_LAB2_DIR, output=None):
    """Write unified results/lab2/run-index.csv and return row count."""
    base = Path(lab2_dir)
    out = Path(output) if output is not None else base / 'run-index.csv'
    rows = collect_lab2_rows(base)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main():
    """CLI entry point to rebuild results/lab2/run-index.csv."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lab2-dir', default=str(DEFAULT_LAB2_DIR))
    parser.add_argument('--output', default=None)
    args = parser.parse_args()
    count = build_index(args.lab2_dir, args.output)
    print(f'Wrote {count} rows to {args.output or (Path(args.lab2_dir) / "run-index.csv")}')


if __name__ == '__main__':
    main()
