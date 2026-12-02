"""W3 Lab 2: Class-imbalance, non-i.i.d. clustering, and tuning-policy analysis.

Local smoke:
  python experiments/run_imbalance_analysis.py --smoke --datasets w8a sst2 --wandb-mode disabled --output results/lab2/imbalance-smoke
Full 5-seed local run:
  python experiments/run_imbalance_analysis.py --datasets w8a sst2 --wandb-mode disabled --output results/lab2/imbalance-local
Online W&B sync:
  python experiments/run_imbalance_analysis.py --datasets w8a sst2 --wandb-mode online --wandb-entity YOUR_ENTITY --output results/lab2/imbalance-online
"""
import argparse
from collections import defaultdict
import csv
import hashlib
import importlib.metadata
from itertools import product
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split

from experiments.run_ablations import ExponentialAverageEnsemble
from experiments.run_reproduction import write_json
from scripts.plot_lab2_style import (
    METHOD_COLORS,
    METHOD_LABELS,
    PALETTE,
    apply_lab2_style,
    get_font_properties,
    save_figure,
    style_axes,
)
from src.data.loader import load_dataset, split_data, validate_features
from src.evaluation.metrics import (
    accuracy,
    balanced_accuracy,
    checkpoint_steps,
    class_recall,
    minority_recall,
    relative_oracle_performance,
    sparsity,
)
from src.evaluation.tracking import track_run
from src.models.fsol import FSOL
from src.models.pac import PAC
from src.wat.wat import WAT

SCENARIOS = ('natural_iid', 'imbalance_95_5', 'imbalance_99_1', 'class_clustered')
IMBALANCE_METHODS = ('base', 'wat-standard', 'wat-exponential', 'wat-standard-vz', 'ema')
TUNING_POLICIES = (
    'validation_only_acc',
    'validation_only_bal_acc',
    'appendix_b2_ceil',
    'appendix_b2_band_0.025',
)
DEFAULT_PAC_GRID = (0.001, 0.01, 0.1, 1.0, 10.0, 100.0, 1000.0)
DEFAULT_FSOL_ETA = (0.125, 0.25, 0.5, 1.0, 2.0, 4.0)
DEFAULT_FSOL_LAMBDA = (0.0, 0.01, 0.1, 1.0)
DEFAULT_SYNTHETIC_PARAMS = {
    'pac': {'C_err': 1.0},
    'fsol': {'eta': 0.5, 'lambda_': 0.01},
}


def _stream_hash(X, y):
    """Hash CSR or dense features and labels into a reproducible SHA256 digest."""
    from scipy import sparse

    digest = hashlib.sha256(np.asarray(X.shape, dtype='<i8').tobytes())
    if sparse.issparse(X):
        for arr in (X.indptr, X.indices, X.data):
            digest.update(arr.tobytes())
    else:
        digest.update(np.asarray(X, dtype=float).tobytes())
    digest.update(np.asarray(y, dtype=np.int8).tobytes())
    return digest.hexdigest()


def _detect_minority_label(y):
    """Return minority label in {-1, +1}; ties break to +1."""
    n_pos = int(np.sum(y == 1))
    n_neg = int(np.sum(y == -1))
    return 1 if n_pos <= n_neg else -1


def build_imbalanced_stream(X_train, y_train, scenario, seed, n_blocks=4):
    """Construct an imbalance or non-i.i.d. clustered training stream without duplication.

    Parameters: training feature matrix, binary {-1, +1} labels, scenario name in
    ('natural_iid', 'imbalance_95_5', 'imbalance_99_1', 'class_clustered'), integer seed,
    and even block count >= 2 for class_clustered interleaving.
    Returns: (X_stream, y_stream, selected_indices, stream_metadata_dict).
    """
    if scenario not in SCENARIOS:
        raise ValueError(f'Unsupported scenario: {scenario}')
    if n_blocks < 2 or n_blocks % 2 != 0:
        raise ValueError('n_blocks must be an even integer >= 2')
    X_valid, y_valid = validate_features(X_train, y_train)
    minority_label = _detect_minority_label(y_valid)
    majority_label = -minority_label
    min_idx = np.flatnonzero(y_valid == minority_label)
    maj_idx = np.flatnonzero(y_valid == majority_label)
    if not len(min_idx) or not len(maj_idx):
        raise ValueError('Both classes must appear in X_train/y_train')

    rng = np.random.default_rng(seed)
    if scenario == 'natural_iid':
        selected = rng.permutation(len(y_valid))
    elif scenario in ('imbalance_95_5', 'imbalance_99_1'):
        target = 0.05 if scenario == 'imbalance_95_5' else 0.01
        natural_ratio = len(min_idx) / len(y_valid)
        if natural_ratio < target:
            keep_min = rng.permutation(min_idx)
            n_maj_keep = min(len(maj_idx), max(1, round(len(keep_min) * (1.0 - target) / target)))
            keep_maj = rng.choice(maj_idx, size=n_maj_keep, replace=False)
        else:
            keep_maj = rng.permutation(maj_idx)
            n_min_keep = min(len(min_idx), max(1, round(len(keep_maj) * target / (1.0 - target))))
            keep_min = rng.choice(min_idx, size=n_min_keep, replace=False)
        selected = np.concatenate([keep_maj, keep_min])
        rng.shuffle(selected)
    else:
        maj_perm = rng.permutation(maj_idx)
        min_perm = rng.permutation(min_idx)
        chunks_per_class = n_blocks // 2
        maj_chunks = np.array_split(maj_perm, chunks_per_class)
        min_chunks = np.array_split(min_perm, chunks_per_class)
        ordered = []
        for maj_chunk, min_chunk in zip(maj_chunks, min_chunks):
            ordered.append(maj_chunk)
            ordered.append(min_chunk)
        selected = np.concatenate(ordered)

    X_stream = X_valid[selected]
    y_stream = y_valid[selected]
    n_min = int(np.sum(y_stream == minority_label))
    n_maj = int(np.sum(y_stream == majority_label))
    meta = {
        'scenario': scenario,
        'seed': int(seed),
        'minority_label': int(minority_label),
        'majority_label': int(majority_label),
        'n_train_source': int(len(y_valid)),
        'n_train_stream': int(len(y_stream)),
        'n_minority': n_min,
        'n_majority': n_maj,
        'achieved_minority_fraction': float(n_min / len(y_stream)),
        'unique_indices': int(len(np.unique(selected)) == len(selected)),
        'stream_sha256': _stream_hash(X_stream, y_stream),
    }
    return X_stream, y_stream, selected.astype(np.int64), meta


def load_selected_parameters(dataset, learner, tuning_root=None):
    """Load Lab 1 Appendix B.2 tuned parameters or synthetic fallback defaults."""
    if dataset == 'synthetic':
        return dict(DEFAULT_SYNTHETIC_PARAMS[learner]), {'policy': 'synthetic_default'}
    root = Path(tuning_root) if tuning_root is not None else ROOT / 'results' / 'tuning'
    path = root / dataset / learner / 'selection.json'
    payload = json.loads(path.read_text(encoding='utf-8'))
    return dict(payload['selected']['parameters']), {
        'policy': 'appendix_b2_ceil',
        'source_file': str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        'top_count': payload.get('top_count'),
    }


def select_band_025_parameters(selection_payload):
    """Apply author's top_acc - 0.025 highest-ROP selection on Lab 1 tuning configs."""
    configs = selection_payload['configurations']
    top_acc = max(row['mean_final_accuracy'] for row in configs)
    eligible = [row for row in configs if row['mean_final_accuracy'] >= top_acc - 0.025]
    chosen = sorted(
        eligible,
        key=lambda row: (-row['mean_rop'], -row['mean_final_accuracy'], json.dumps(row['parameters'], sort_keys=True)),
    )[0]
    return dict(chosen['parameters']), {
        'policy': 'appendix_b2_band_0.025',
        'top_final_accuracy': float(top_acc),
        'eligible_count': len(eligible),
    }


def _make_learner(n_features, learner, params):
    """Instantiate PAC or FSOL base learner from explicit hyperparameters."""
    if learner == 'pac':
        return PAC(n_features, C_err=float(params['C_err']))
    if learner == 'fsol':
        return FSOL(n_features, eta=float(params['eta']), lambda_=float(params['lambda_']))
    raise ValueError(f'Unsupported learner: {learner}')


def _build_method_models(n_features, learner, params, seed, K=64, gamma=0.9):
    """Build paired models sharing identical base learner configuration and WAT RNG seed."""
    def base():
        return _make_learner(n_features, learner, params)

    wat_seed = int(seed) + 200000
    return {
        'base': base(),
        'wat-standard': WAT(base(), K=K, weighting='standard', averaging='simple', voting_zeroing=False, seed=wat_seed),
        'wat-exponential': WAT(base(), K=K, weighting='exponential', averaging='simple', voting_zeroing=False, seed=wat_seed),
        'wat-standard-vz': WAT(base(), K=K, weighting='standard', averaging='simple', voting_zeroing=True, seed=wat_seed),
        'ema': ExponentialAverageEnsemble(base(), gamma=gamma),
    }


def _predict_binary(X, weights):
    """Compute binary {-1, +1} predictions with sign(0) -> +1 matching repo convention."""
    scores = np.asarray(X @ weights).reshape(-1)
    return np.where(scores >= 0, 1, -1)


def _reservoir_stats(model):
    """Inspect WAT reservoir survival statistics via public candidates tuple."""
    reservoir = getattr(model, 'reservoir', None)
    if reservoir is None:
        return None, None, None
    cands = reservoir.candidates
    if not cands:
        return 0, None, None
    survivals = [c.survival for c in cands]
    return len(cands), float(np.mean(survivals)), int(max(survivals))


def evaluate_imbalance_trial(
    X_stream,
    y_stream,
    X_test,
    y_test,
    learner,
    params,
    seed,
    minority_label,
    K=64,
    gamma=0.9,
    checkpoint_target=50,
    methods=IMBALANCE_METHODS,
):
    """Run paired single-pass online training and held-out evaluation on imbalanced stream."""
    models = {
        name: model
        for name, model in _build_method_models(X_stream.shape[1], learner, params, seed, K=K, gamma=gamma).items()
        if name in methods
    }
    majority_label = -int(minority_label)
    n_stream = len(y_stream)
    steps = set(checkpoint_steps(n_stream, target=checkpoint_target).tolist())
    elapsed = {name: 0.0 for name in models}
    checkpoints = []

    for step in range(n_stream + 1):
        if step in steps:
            for name, model in models.items():
                w = model.get_weights()
                pred = _predict_binary(X_test, w)
                checkpoints.append({
                    'step': step,
                    'model': name,
                    'accuracy': accuracy(y_test, pred),
                    'balanced_accuracy': balanced_accuracy(y_test, pred),
                    'minority_recall': minority_recall(y_test, pred, minority_label=minority_label),
                    'majority_recall': class_recall(y_test, pred, majority_label),
                    'sparsity': sparsity(w),
                })
        if step < n_stream:
            x_row = X_stream[step]
            y_val = int(y_stream[step])
            for name, model in models.items():
                started = time.perf_counter()
                model.update(x_row, y_val)
                elapsed[name] += time.perf_counter() - started

    base_acc_traj = [r['accuracy'] for r in checkpoints if r['model'] == 'base']
    base_bal_traj = [r['balanced_accuracy'] for r in checkpoints if r['model'] == 'base']
    metrics = {}
    for name, model in models.items():
        rows = [r for r in checkpoints if r['model'] == name]
        w_final = model.get_weights()
        pred_final = _predict_binary(X_test, w_final)
        maj_frac = float(np.mean(pred_final == majority_label))
        res_count, mean_surv, max_surv = _reservoir_stats(model)
        metrics[name] = {
            'final_accuracy': rows[-1]['accuracy'],
            'final_balanced_accuracy': rows[-1]['balanced_accuracy'],
            'final_minority_recall': rows[-1]['minority_recall'],
            'final_majority_recall': rows[-1]['majority_recall'],
            'final_sparsity': rows[-1]['sparsity'],
            'rop_accuracy': relative_oracle_performance(base_acc_traj, [r['accuracy'] for r in rows]),
            'rop_balanced_accuracy': relative_oracle_performance(base_bal_traj, [r['balanced_accuracy'] for r in rows]),
            'majority_predict_fraction': maj_frac,
            'train_seconds': elapsed[name],
            'reservoir_count': res_count,
            'mean_reservoir_survival': mean_surv,
            'max_reservoir_survival': max_surv,
        }
    return metrics, checkpoints


def select_validation_parameters(X_train, y_train, learner, seed, val_fraction=0.2, grid_override=None):
    """Select hyperparameters strictly on an 80/20 subtrain/validation split without touching X_test."""
    n_pos = int(np.sum(y_train == 1))
    n_neg = int(np.sum(y_train == -1))
    stratify = y_train if min(n_pos, n_neg) >= 5 else None
    sub_idx, val_idx = train_test_split(
        np.arange(len(y_train)),
        train_size=1.0 - val_fraction,
        random_state=int(seed) + 300000,
        stratify=stratify,
    )
    X_sub, y_sub = X_train[sub_idx], y_train[sub_idx]
    X_val, y_val = X_train[val_idx], y_train[val_idx]

    if grid_override is not None:
        settings = list(grid_override)
    elif learner == 'pac':
        settings = [{'C_err': float(c)} for c in DEFAULT_PAC_GRID]
    else:
        settings = [{'eta': float(e), 'lambda_': float(l)} for e, l in product(DEFAULT_FSOL_ETA, DEFAULT_FSOL_LAMBDA)]

    evaluated = []
    for params in settings:
        model = _make_learner(X_sub.shape[1], learner, params)
        for step in range(len(y_sub)):
            model.update(X_sub[step], int(y_sub[step]))
        pred_val = _predict_binary(X_val, model.get_weights())
        val_acc = accuracy(y_val, pred_val)
        val_bal = balanced_accuracy(y_val, pred_val) if (np.any(y_val == 1) and np.any(y_val == -1)) else val_acc
        evaluated.append({
            'parameters': params,
            'val_accuracy': val_acc,
            'val_balanced_accuracy': val_bal,
        })

    best_acc = sorted(
        evaluated,
        key=lambda r: (-r['val_accuracy'], json.dumps(r['parameters'], sort_keys=True)),
    )[0]
    best_bal = sorted(
        evaluated,
        key=lambda r: (-r['val_balanced_accuracy'], json.dumps(r['parameters'], sort_keys=True)),
    )[0]
    return {
        'validation_only_acc': dict(best_acc['parameters']),
        'validation_only_bal_acc': dict(best_bal['parameters']),
        'metadata': {
            'n_subtrain': int(len(sub_idx)),
            'n_val': int(len(val_idx)),
            'val_acc_score': float(best_acc['val_accuracy']),
            'val_bal_acc_score': float(best_bal['val_balanced_accuracy']),
            'n_candidates': len(settings),
        },
    }


def _load_bundle_for_dataset(dataset, seed, max_samples=None, sources=None):
    """Load synthetic or HF-pinned dataset bundle with deterministic seeded split."""
    if dataset == 'synthetic':
        n = max_samples or 600
        X, y = make_classification(
            n_samples=n,
            n_features=20,
            n_informative=8,
            n_redundant=2,
            weights=[0.85, 0.15],
            random_state=seed,
        )
        return split_data(
            X,
            2 * y - 1,
            seed=seed,
            metadata={'dataset': 'synthetic', 'development_subset': True},
        )
    source_file = sources or str(ROOT / 'configs' / 'data_sources.json')
    return load_dataset(dataset, seed=seed, source_file=source_file, max_samples=max_samples)


def _collect_environment():
    """Capture git commit, Python, and library versions for provenance."""
    try:
        commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        dirty = bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True).strip())
    except (OSError, subprocess.CalledProcessError):
        commit, dirty = None, None
    versions = {}
    for pkg in ('numpy', 'scipy', 'scikit-learn', 'matplotlib', 'wandb', 'huggingface-hub', 'pyarrow'):
        try:
            versions[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            versions[pkg] = None
    return {
        'python': platform.python_version(),
        'platform': platform.platform(),
        'git_commit': commit,
        'dirty': dirty,
        'packages': versions,
        'scope': 'W3 Lab 2 class imbalance, non-i.i.d. class-clustered stream, and tuning-policy control',
    }


def _write_csv(path, rows):
    """Write list of dicts to CSV when non-empty."""
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with Path(path).open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _aggregate_groups(rows, group_keys, metric_keys):
    """Compute mean and sample SD across seeds for each group key."""
    grouped = defaultdict(list)
    for row in rows:
        grouped[tuple(row[k] for k in group_keys)].append(row)
    summary = []
    for key, items in sorted(grouped.items()):
        out = dict(zip(group_keys, key))
        out['n_seeds'] = len(items)
        out['seeds'] = ','.join(str(r['seed']) for r in items)
        for metric in metric_keys:
            vals = [float(r[metric]) for r in items if r.get(metric) is not None and r.get(metric) != '']
            if vals:
                out[metric + '_mean'] = statistics.mean(vals)
                out[metric + '_sd'] = statistics.stdev(vals) if len(vals) > 1 else 0.0
            else:
                out[metric + '_mean'] = None
                out[metric + '_sd'] = None
        summary.append(out)
    return summary


def _plot_imbalance_results(grouped_rows, plots_dir):
    """Plot Balanced Accuracy and Minority Recall across W3 scenarios per dataset."""
    if not grouped_rows:
        return []
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    apply_lab2_style()
    datasets = sorted({r['dataset'] for r in grouped_rows})
    learners = sorted({r['learner'] for r in grouped_rows})
    created = []
    for learner in learners:
        fig, axes = plt.subplots(2, len(datasets), figsize=(5.2 * len(datasets), 6.8), squeeze=False)
        methods = [m for m in IMBALANCE_METHODS if any(r['method'] == m and r['learner'] == learner for r in grouped_rows)]
        x_idx = np.arange(len(SCENARIOS))
        short_labels = ['Natural\ni.i.d.', '95:5\nImbal.', '99:1\nImbal.', 'Class-\nClustered']
        width = 0.8 / max(1, len(methods))

        for col, ds in enumerate(datasets):
            for row_idx, (metric, ylabel) in enumerate((
                ('final_balanced_accuracy', 'Balanced Accuracy'),
                ('final_minority_recall', 'Minority Recall'),
            )):
                ax = axes[row_idx][col]
                for m_idx, method in enumerate(methods):
                    offset = (m_idx - (len(methods) - 1) / 2.0) * width
                    means, sds = [], []
                    for scen in SCENARIOS:
                        match = [
                            r for r in grouped_rows
                            if r['dataset'] == ds and r['learner'] == learner
                            and r['scenario'] == scen and r['method'] == method
                        ]
                        means.append(100.0 * match[0][metric + '_mean'] if match and match[0][metric + '_mean'] is not None else 0.0)
                        sds.append(100.0 * match[0][metric + '_sd'] if match and match[0][metric + '_sd'] is not None else 0.0)
                    ax.bar(
                        x_idx + offset,
                        means,
                        width=width * 0.9,
                        yerr=sds,
                        capsize=2.5,
                        color=METHOD_COLORS.get(method, PALETTE['muted']),
                        label=METHOD_LABELS.get(method, method) if (row_idx == 0 and col == 0) else None,
                        error_kw={'elinewidth': 0.9, 'ecolor': PALETTE['ink']},
                    )
                ax.set_xticks(x_idx)
                ax.set_xticklabels(short_labels)
                ax.set_ylim(0, 108)
                style_axes(
                    ax,
                    ylabel=f'{ylabel} (%)' if col == 0 else None,
                    title=f'{ds.upper()} ({learner.upper()})' if row_idx == 0 else None,
                    grid_axis='y',
                )
        handles, labels = axes[0][0].get_legend_handles_labels()
        if handles:
            fig.legend(handles, labels, loc='upper center', ncol=len(methods), frameon=True, bbox_to_anchor=(0.5, 1.02))
        fig.suptitle(
            f'W3 Imbalance & Class-Clustered Stream ({learner.upper()}, K=64, Mean +/- 1 SD)',
            fontproperties=get_font_properties('bold', 12.0),
            color=PALETTE['navy'],
            y=1.06,
        )
        fig.tight_layout()
        stem = Path(plots_dir) / f'w3_imbalance_balanced_recall_{learner}'
        created.extend(save_figure(fig, stem, dpi=300))
        plt.close(fig)
    return created


def _plot_tuning_results(grouped_rows, plots_dir):
    """Plot WAT minus Base deltas across Validation-only vs Appendix B.2 tuning policies."""
    if not grouped_rows:
        return []
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    apply_lab2_style()
    datasets = sorted({r['dataset'] for r in grouped_rows})
    learners = sorted({r['learner'] for r in grouped_rows})
    policies = [p for p in TUNING_POLICIES if any(r['policy'] == p for r in grouped_rows)]
    policy_labels = {
        'validation_only_acc': 'Val-only\n(Acc)',
        'validation_only_bal_acc': 'Val-only\n(Bal. Acc)',
        'appendix_b2_ceil': 'App. B.2\n(ceil 2.5%)',
        'appendix_b2_band_0.025': 'App. B.2\n(band 2.5%)',
    }
    policy_colors = {
        'validation_only_acc': PALETTE['teal'],
        'validation_only_bal_acc': PALETTE['blue'],
        'appendix_b2_ceil': PALETTE['amber'],
        'appendix_b2_band_0.025': PALETTE['crimson'],
    }

    fig, axes = plt.subplots(len(learners), len(datasets), figsize=(5.2 * len(datasets), 3.6 * len(learners)), squeeze=False)
    x_idx = np.arange(len(policies))
    metrics_to_plot = [
        ('delta_wat_minus_base_acc', 'Delta Acc (pp)', 100.0, 0),
        ('delta_wat_minus_base_bal_acc', 'Delta Bal. Acc (pp)', 100.0, 1),
    ]
    width = 0.34
    for r_idx, learner in enumerate(learners):
        for c_idx, ds in enumerate(datasets):
            ax = axes[r_idx][c_idx]
            ax.axhline(0.0, color=PALETTE['muted'], linewidth=1.0, linestyle='--')
            for m_key, m_label, scale, shift in metrics_to_plot:
                offset = (shift - 0.5) * width
                means, sds = [], []
                for pol in policies:
                    match = [
                        r for r in grouped_rows
                        if r['dataset'] == ds and r['learner'] == learner and r['policy'] == pol
                    ]
                    means.append(scale * match[0][m_key + '_mean'] if match and match[0][m_key + '_mean'] is not None else 0.0)
                    sds.append(scale * match[0][m_key + '_sd'] if match and match[0][m_key + '_sd'] is not None else 0.0)
                hatch = '//' if shift == 1 else None
                colors = [policy_colors[p] for p in policies]
                ax.bar(
                    x_idx + offset,
                    means,
                    width=width * 0.9,
                    yerr=sds,
                    capsize=2.5,
                    color=colors,
                    alpha=0.92 if shift == 0 else 0.65,
                    hatch=hatch,
                    edgecolor=PALETTE['ink'] if shift == 1 else 'none',
                    label=m_label if (r_idx == 0 and c_idx == 0) else None,
                    error_kw={'elinewidth': 0.9, 'ecolor': PALETTE['ink']},
                )
            ax.set_xticks(x_idx)
            ax.set_xticklabels([policy_labels.get(p, p) for p in policies])
            style_axes(
                ax,
                ylabel=f'{learner.upper()}: WAT - Base (pp)' if c_idx == 0 else None,
                title=f'{ds.upper()} ({learner.upper()})',
                grid_axis='y',
            )
    handles, labels = axes[0][0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc='upper center', ncol=2, frameon=True, bbox_to_anchor=(0.5, 1.03))
    fig.suptitle(
        'W3 Tuning Policy Control: Validation-Only vs Appendix B.2 (K=64, Mean +/- 1 SD)',
        fontproperties=get_font_properties('bold', 12.0),
        color=PALETTE['navy'],
        y=1.08,
    )
    fig.tight_layout()
    created = save_figure(fig, Path(plots_dir) / 'w3_tuning_policy_comparison', dpi=300)
    plt.close(fig)
    return list(created)


def run_suite(
    output,
    datasets=('w8a', 'sst2'),
    learners=('pac', 'fsol'),
    seeds=(42, 43, 44, 45, 46),
    suite='all',
    smoke=False,
    max_samples=None,
    K=64,
    gamma=0.9,
    wandb_mode='disabled',
    wandb_project='wrs-reproduction-group8',
    wandb_entity=None,
    sources=None,
    tuning_root=None,
):
    """Execute W3 imbalance and/or tuning-control suites and save CSVs, JSONs, and plots."""
    if suite not in ('imbalance', 'tuning_control', 'all'):
        raise ValueError(f'Unsupported suite: {suite}')
    if wandb_mode == 'online':
        from dotenv import load_dotenv
        import wandb

        load_dotenv(ROOT / '.env', override=False)
        if not wandb.api.api_key:
            raise RuntimeError('Authenticate first with python -m wandb login; no offline fallback')

    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)
    environment = _collect_environment()
    write_json(out / 'environment.json', environment)

    run_seeds = [seeds[0]] if smoke else list(seeds)
    eff_max_samples = (max_samples or 1200) if smoke else max_samples
    imbalance_rows = []
    tuning_rows = []

    bundle_cache = {}
    for ds in datasets:
        for seed in run_seeds:
            bundle_cache[(ds, seed)] = _load_bundle_for_dataset(ds, seed, max_samples=eff_max_samples, sources=sources)

    if suite in ('imbalance', 'all'):
        for ds in datasets:
            for learner in learners:
                params, param_meta = load_selected_parameters(ds, learner, tuning_root=tuning_root)
                for scenario in SCENARIOS:
                    for seed in run_seeds:
                        bundle = bundle_cache[(ds, seed)]
                        X_stream, y_stream, selected_idx, stream_meta = build_imbalanced_stream(
                            bundle.X_train, bundle.y_train, scenario, seed=seed + 400000
                        )
                        trial_dir = out / 'imbalance' / ds / learner / scenario / f'seed-{seed}'
                        trial_dir.mkdir(parents=True)
                        tags = ['lab2-empirical-demo', 'weakness-imbalance', 'imbalance', ds, scenario]
                        if smoke:
                            tags.append('smoke-test')
                        config = {
                            'experiment': 'w3-imbalance',
                            'dataset': ds,
                            'learner': learner,
                            'scenario': scenario,
                            'seed': int(seed),
                            'K': int(K),
                            'gamma': float(gamma),
                            'parameters': params,
                            'parameter_source': param_meta,
                            'data': bundle.metadata,
                            'stream': stream_meta,
                            'smoke': bool(smoke),
                            'tags': tags,
                        }
                        write_json(trial_dir / 'config.json', config)
                        write_json(trial_dir / 'environment.json', environment)
                        np.savez_compressed(
                            trial_dir / 'stream-indices.npz',
                            train_source=bundle.train_indices,
                            test_source=bundle.test_indices,
                            selected_stream=selected_idx,
                        )
                        metrics, checkpoints = evaluate_imbalance_trial(
                            X_stream,
                            y_stream,
                            bundle.X_test,
                            bundle.y_test,
                            learner=learner,
                            params=params,
                            seed=seed,
                            minority_label=stream_meta['minority_label'],
                            K=K,
                            gamma=gamma,
                        )
                        _write_csv(trial_dir / 'checkpoints.csv', checkpoints)
                        write_json(trial_dir / 'metrics.json', metrics)

                        url = track_run(
                            config,
                            checkpoints,
                            metrics,
                            trial_dir,
                            mode=wandb_mode,
                            project=wandb_project,
                            entity=wandb_entity,
                            tags=tags,
                            artifact_files=('config.json', 'environment.json', 'checkpoints.csv', 'metrics.json', 'stream-indices.npz'),
                        )
                        status_str = 'development_local' if smoke else ('completed_online' if url else 'completed_local')
                        run_state = {
                            'status': status_str,
                            'wandb_url': url or '',
                            'reportable': bool(url and not smoke),
                            'tags': tags,
                        }
                        write_json(trial_dir / 'run.json', run_state)
                        rel_dir = str(trial_dir.relative_to(ROOT)) if trial_dir.is_relative_to(ROOT) else str(trial_dir)
                        for method, mvals in metrics.items():
                            imbalance_rows.append({
                                'dataset': ds,
                                'learner': learner,
                                'scenario': scenario,
                                'method': method,
                                'seed': int(seed),
                                'K': int(K),
                                'n_train_stream': stream_meta['n_train_stream'],
                                'minority_label': stream_meta['minority_label'],
                                'achieved_minority_fraction': stream_meta['achieved_minority_fraction'],
                                'stream_sha256': stream_meta['stream_sha256'],
                                'status': status_str,
                                'wandb_url': url or '',
                                'tags': ';'.join(tags),
                                'path': rel_dir,
                                **mvals,
                            })

        _write_csv(out / 'imbalance_summary.csv', imbalance_rows)
        imbalance_grouped = _aggregate_groups(
            imbalance_rows,
            ('dataset', 'learner', 'scenario', 'method'),
            (
                'final_accuracy',
                'final_balanced_accuracy',
                'final_minority_recall',
                'final_majority_recall',
                'final_sparsity',
                'rop_accuracy',
                'rop_balanced_accuracy',
                'majority_predict_fraction',
                'reservoir_count',
                'mean_reservoir_survival',
            ),
        )
        _write_csv(out / 'imbalance_grouped.csv', imbalance_grouped)
    else:
        imbalance_grouped = []

    if suite in ('tuning_control', 'all'):
        for ds in datasets:
            for learner in learners:
                ceil_params, _ = load_selected_parameters(ds, learner, tuning_root=tuning_root)
                if ds == 'synthetic':
                    band_params = dict(ceil_params)
                else:
                    sel_path = (Path(tuning_root) if tuning_root is not None else ROOT / 'results' / 'tuning') / ds / learner / 'selection.json'
                    band_params, _ = select_band_025_parameters(json.loads(sel_path.read_text(encoding='utf-8')))

                for seed in run_seeds:
                    bundle = bundle_cache[(ds, seed)]
                    val_sel = select_validation_parameters(bundle.X_train, bundle.y_train, learner, seed)
                    policy_map = {
                        'validation_only_acc': val_sel['validation_only_acc'],
                        'validation_only_bal_acc': val_sel['validation_only_bal_acc'],
                        'appendix_b2_ceil': ceil_params,
                        'appendix_b2_band_0.025': band_params,
                    }
                    minority_label = _detect_minority_label(bundle.y_train)
                    for policy, params in policy_map.items():
                        trial_dir = out / 'tuning_control' / ds / learner / policy / f'seed-{seed}'
                        trial_dir.mkdir(parents=True)
                        tags = ['lab2-empirical-demo', 'weakness-imbalance', 'tuning-control', ds, policy]
                        if smoke:
                            tags.append('smoke-test')
                        config = {
                            'experiment': 'w3-tuning-control',
                            'dataset': ds,
                            'learner': learner,
                            'policy': policy,
                            'seed': int(seed),
                            'K': int(K),
                            'parameters': params,
                            'validation_metadata': val_sel['metadata'],
                            'data': bundle.metadata,
                            'smoke': bool(smoke),
                            'tags': tags,
                        }
                        write_json(trial_dir / 'config.json', config)
                        write_json(trial_dir / 'environment.json', environment)
                        np.savez_compressed(
                            trial_dir / 'stream-indices.npz',
                            train_source=bundle.train_indices,
                            test_source=bundle.test_indices,
                        )
                        metrics, checkpoints = evaluate_imbalance_trial(
                            bundle.X_train,
                            bundle.y_train,
                            bundle.X_test,
                            bundle.y_test,
                            learner=learner,
                            params=params,
                            seed=seed,
                            minority_label=minority_label,
                            K=K,
                            gamma=gamma,
                            methods=('base', 'wat-standard'),
                        )
                        _write_csv(trial_dir / 'checkpoints.csv', checkpoints)
                        write_json(trial_dir / 'metrics.json', metrics)
                        url = track_run(
                            config,
                            checkpoints,
                            metrics,
                            trial_dir,
                            mode=wandb_mode,
                            project=wandb_project,
                            entity=wandb_entity,
                            tags=tags,
                            artifact_files=('config.json', 'environment.json', 'checkpoints.csv', 'metrics.json', 'stream-indices.npz'),
                        )
                        status_str = 'development_local' if smoke else ('completed_online' if url else 'completed_local')
                        write_json(
                            trial_dir / 'run.json',
                            {'status': status_str, 'wandb_url': url or '', 'reportable': bool(url and not smoke), 'tags': tags},
                        )
                        rel_dir = str(trial_dir.relative_to(ROOT)) if trial_dir.is_relative_to(ROOT) else str(trial_dir)
                        b = metrics['base']
                        w = metrics['wat-standard']
                        tuning_rows.append({
                            'dataset': ds,
                            'learner': learner,
                            'policy': policy,
                            'seed': int(seed),
                            'parameters': json.dumps(params, sort_keys=True),
                            'base_acc': b['final_accuracy'],
                            'base_bal_acc': b['final_balanced_accuracy'],
                            'base_min_recall': b['final_minority_recall'],
                            'wat_acc': w['final_accuracy'],
                            'wat_bal_acc': w['final_balanced_accuracy'],
                            'wat_min_recall': w['final_minority_recall'],
                            'wat_rop_acc': w['rop_accuracy'],
                            'wat_rop_bal_acc': w['rop_balanced_accuracy'],
                            'delta_wat_minus_base_acc': w['final_accuracy'] - b['final_accuracy'],
                            'delta_wat_minus_base_bal_acc': w['final_balanced_accuracy'] - b['final_balanced_accuracy'],
                            'delta_wat_minus_base_min_recall': w['final_minority_recall'] - b['final_minority_recall'],
                            'status': status_str,
                            'wandb_url': url or '',
                            'tags': ';'.join(tags),
                            'path': rel_dir,
                        })

        _write_csv(out / 'tuning_comparison.csv', tuning_rows)
        tuning_grouped = _aggregate_groups(
            tuning_rows,
            ('dataset', 'learner', 'policy'),
            (
                'base_acc',
                'base_bal_acc',
                'base_min_recall',
                'wat_acc',
                'wat_bal_acc',
                'wat_min_recall',
                'wat_rop_acc',
                'wat_rop_bal_acc',
                'delta_wat_minus_base_acc',
                'delta_wat_minus_base_bal_acc',
                'delta_wat_minus_base_min_recall',
            ),
        )
        _write_csv(out / 'tuning_grouped.csv', tuning_grouped)
    else:
        tuning_grouped = []

    plots_dir = out / 'plots'
    plots_dir.mkdir(exist_ok=True)
    _plot_imbalance_results(imbalance_grouped, plots_dir)
    _plot_tuning_results(tuning_grouped, plots_dir)
    return {'imbalance_rows': len(imbalance_rows), 'tuning_rows': len(tuning_rows), 'output': str(out)}


def main(argv=None):
    """Parse CLI arguments and run W3 Lab 2 imbalance and tuning-policy suites."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--datasets', nargs='+', default=['w8a', 'sst2'])
    p.add_argument('--learners', nargs='+', choices=['pac', 'fsol'], default=['pac', 'fsol'])
    p.add_argument('--seeds', nargs='+', type=int, default=[42, 43, 44, 45, 46])
    p.add_argument('--suite', choices=['imbalance', 'tuning_control', 'all'], default='all')
    p.add_argument('--smoke', action='store_true')
    p.add_argument('--max-samples', type=int, default=None)
    p.add_argument('--K', type=int, default=64)
    p.add_argument('--gamma', type=float, default=0.9)
    p.add_argument('--wandb-mode', choices=['disabled', 'offline', 'online'], default='disabled')
    p.add_argument('--wandb-project', default='wrs-reproduction-group8')
    p.add_argument('--wandb-entity', default=None)
    p.add_argument('--sources', default=None)
    p.add_argument('--output', required=True)
    args = p.parse_args(argv)
    summary = run_suite(
        output=args.output,
        datasets=args.datasets,
        learners=args.learners,
        seeds=args.seeds,
        suite=args.suite,
        smoke=args.smoke,
        max_samples=args.max_samples,
        K=args.K,
        gamma=args.gamma,
        wandb_mode=args.wandb_mode,
        wandb_project=args.wandb_project,
        wandb_entity=args.wandb_entity,
        sources=args.sources,
    )
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
