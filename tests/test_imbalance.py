"""Offline unit and smoke tests for Lab 2 tracking tags, W3 imbalance metrics, and plot style."""
import csv
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock

import numpy as np
import pytest
from scipy.sparse import csr_matrix

from experiments.run_imbalance_analysis import (
    build_imbalanced_stream,
    run_suite,
    select_band_025_parameters,
)
from scripts.plot_lab2_style import PALETTE, apply_lab2_style, save_figure, style_axes
from src.evaluation.metrics import balanced_accuracy, class_recall, minority_recall
from src.evaluation.tracking import track_run


def test_imbalance_metrics_validation_and_values():
    y_true = np.array([1, 1, -1, -1, -1, -1])
    y_pred = np.array([1, -1, -1, -1, -1, 1])
    assert class_recall(y_true, y_pred, 1) == pytest.approx(0.5)
    assert class_recall(y_true, y_pred, -1) == pytest.approx(0.75)
    assert balanced_accuracy(y_true, y_pred) == pytest.approx(0.625)
    assert minority_recall(y_true, y_pred) == pytest.approx(0.5)
    assert class_recall([1, 1], [1, 1], -1) is None
    with pytest.raises(ValueError):
        balanced_accuracy([1, 1], [1, 1])
    with pytest.raises(ValueError):
        class_recall([1, -1], [1, -1], 0)


def test_tracking_supports_lab2_tags_and_backward_compat(tmp_path, monkeypatch):
    for fname in ('config.json', 'environment.json', 'checkpoints.csv', 'metrics.json', 'split-indices.npz'):
        (tmp_path / fname).write_text('ok', encoding='utf-8')

    captured = {}

    class FakeArtifact:
        def __init__(self, name, type):
            self.name = name
            self.type = type
            self.files = []

        def add_file(self, path):
            self.files.append(Path(path).name)

    fake_run = MagicMock()
    fake_run.id = 'run123'
    fake_run.url = 'https://wandb.ai/group8/wrs-reproduction-group8/runs/run123'

    def fake_init(**kwargs):
        captured['init_kwargs'] = kwargs
        return fake_run

    fake_wandb = SimpleNamespace(init=fake_init, Artifact=FakeArtifact)
    monkeypatch.setitem(sys.modules, 'wandb', fake_wandb)

    url = track_run(
        config={'experiment': 'w3-imbalance'},
        checkpoints=[{'step': 0, 'model': 'wat-standard', 'accuracy': 0.9, 'balanced_accuracy': 0.7, 'sparsity': 0.5}],
        metrics={'wat-standard': {'final_accuracy': 0.9, 'final_balanced_accuracy': 0.7}},
        output=tmp_path,
        mode='online',
        project='wrs-reproduction-group8',
        tags=['lab2-empirical-demo', 'weakness-imbalance', 'lab2-empirical-demo'],
        artifact_files=('config.json', 'metrics.json'),
    )
    assert url == fake_run.url
    assert captured['init_kwargs']['tags'] == ['lab2-empirical-demo', 'weakness-imbalance']
    fake_run.log.assert_called_once_with({
        'train_step': 0,
        'wat-standard/accuracy': 0.9,
        'wat-standard/balanced_accuracy': 0.7,
        'wat-standard/sparsity': 0.5,
    })

    # Backward compatible when tags=None
    track_run(
        config={'experiment': 'repro'},
        checkpoints=[{'step': 0, 'model': 'baseline', 'accuracy': 0.8, 'sparsity': 0.2}],
        metrics={'baseline': {'final_accuracy': 0.8}},
        output=tmp_path,
        mode='offline',
        project='wrs-reproduction-group8',
    )
    assert 'tags' not in captured['init_kwargs']

    with pytest.raises(ValueError):
        track_run({'experiment': 'x'}, [], {}, tmp_path, mode='disabled', tags='lab2')
    with pytest.raises(ValueError):
        track_run({'experiment': 'x'}, [], {}, tmp_path, mode='disabled', tags=[''])


def test_plot_lab2_style_saves_svg_and_png(tmp_path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    apply_lab2_style()
    fig, ax = plt.subplots(figsize=(4, 3))
    ax.bar([0, 1], [0.8, 0.6], color=[PALETTE['teal'], PALETTE['amber']])
    style_axes(ax, xlabel='Method', ylabel='Balanced Acc', title='Smoke Style')
    svg_path, png_path = save_figure(fig, tmp_path / 'styled_plot', dpi=300)
    plt.close(fig)
    assert svg_path.is_file() and svg_path.stat().st_size > 0
    assert png_path.is_file() and png_path.stat().st_size > 0


def test_build_imbalanced_stream_ratios_and_clustering():
    # Balanced source (100 pos, 100 neg)
    X = csr_matrix(np.eye(200, 10))
    y = np.array([1] * 100 + [-1] * 100, dtype=np.int8)

    _, y_95, idx_95, meta_95 = build_imbalanced_stream(X, y, 'imbalance_95_5', seed=42)
    assert len(np.unique(idx_95)) == len(idx_95)
    assert meta_95['achieved_minority_fraction'] == pytest.approx(0.05, abs=0.01)

    _, y_99, idx_99, meta_99 = build_imbalanced_stream(X, y, 'imbalance_99_1', seed=42)
    assert len(np.unique(idx_99)) == len(idx_99)
    assert meta_99['achieved_minority_fraction'] == pytest.approx(0.01, abs=0.01)

    # Already skewed source (~3% minority like w8a -> 95:5 downsamples majority without replacement)
    X_skew = csr_matrix(np.eye(200, 10))
    y_skew = np.array([1] * 6 + [-1] * 194, dtype=np.int8)
    _, _, idx_skew, meta_skew = build_imbalanced_stream(X_skew, y_skew, 'imbalance_95_5', seed=42)
    assert len(np.unique(idx_skew)) == len(idx_skew)
    assert meta_skew['n_minority'] == 6 and meta_skew['achieved_minority_fraction'] == pytest.approx(0.05, abs=0.01)

    # Class-clustered stream creates contiguous alternating single-class blocks and is deterministic
    _, y_c1, idx_c1, _ = build_imbalanced_stream(X, y, 'class_clustered', seed=42, n_blocks=4)
    _, y_c2, idx_c2, _ = build_imbalanced_stream(X, y, 'class_clustered', seed=42, n_blocks=4)
    np.testing.assert_array_equal(idx_c1, idx_c2)
    transitions = int(np.sum(y_c1[1:] != y_c1[:-1]))
    assert transitions == 3  # 4 contiguous blocks => exactly 3 class switches


def test_select_band_025_parameters():
    payload = {
        'configurations': [
            {'parameters': {'C_err': 0.1}, 'mean_final_accuracy': 0.90, 'mean_rop': 0.002},
            {'parameters': {'C_err': 1.0}, 'mean_final_accuracy': 0.89, 'mean_rop': 0.010},
            {'parameters': {'C_err': 100.0}, 'mean_final_accuracy': 0.85, 'mean_rop': 0.050},
        ]
    }
    chosen, meta = select_band_025_parameters(payload)
    assert chosen == {'C_err': 1.0}
    assert meta['eligible_count'] == 2


def test_run_imbalance_analysis_smoke_synthetic_e2e(tmp_path):
    out = tmp_path / 'w3-smoke'
    summary = run_suite(
        output=out,
        datasets=('synthetic',),
        learners=('pac',),
        seeds=(42,),
        suite='all',
        smoke=True,
        max_samples=160,
        K=8,
        wandb_mode='disabled',
    )
    assert summary['imbalance_rows'] == 20  # 4 scenarios * 5 methods * 1 seed
    assert summary['tuning_rows'] == 4  # 4 policies * 1 seed
    assert (out / 'imbalance_summary.csv').is_file()
    assert (out / 'imbalance_grouped.csv').is_file()
    assert (out / 'tuning_comparison.csv').is_file()
    assert (out / 'tuning_grouped.csv').is_file()
    assert (out / 'plots' / 'w3_imbalance_balanced_recall_pac.svg').is_file()
    assert (out / 'plots' / 'w3_imbalance_balanced_recall_pac.png').is_file()
    assert (out / 'plots' / 'w3_tuning_policy_comparison.svg').is_file()
    assert (out / 'plots' / 'w3_tuning_policy_comparison.png').is_file()

    with (out / 'imbalance_summary.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    assert all(r['status'] == 'development_local' and r['wandb_url'] == '' for r in rows)

    with pytest.raises(FileExistsError):
        run_suite(output=out, datasets=('synthetic',), learners=('pac',), seeds=(42,), smoke=True)
