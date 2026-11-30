"""W1 starter: paired Gaussian streams, causal evaluation and reservoir-age diagnostics.

Local development:
  python experiments/run_drift_analysis.py --smoke --output results/lab2/drift-smoke
Synthetic evidence (does NOT cover w8a/sst2):
  python experiments/run_drift_analysis.py --wandb-mode online --wandb-entity YOUR_ENTITY --output results/lab2/drift-synthetic
"""
import argparse
import csv
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import numpy as np
from experiments.run_ablations import ExponentialAverageEnsemble, MovingAverageEnsemble
from src.models.pac import PAC
from src.models.fsol import FSOL
from src.wat.wat import WAT
from src.wat.reservoir import WeightedReservoir


METHODS = ('base', 'wat-standard', 'wat-exponential', 'ema', 'moving-average')


class AgeReservoir(WeightedReservoir):
    """Add birth times to accepted entries without changing sampling or aggregation.

    Parameters match WeightedReservoir. before_offer sets the outgoing model's
    birth time. diagnostics returns count, pre-drift fraction, and mean age.
    Uses the existing _candidate_changed hook; does not draw additional randomness.
    """
    def __init__(self, capacity, weighting, seed):
        super().__init__(capacity, weighting, seed)
        self.before_offer = 0
        self.births = {}

    def _candidate_changed(self, outgoing, incoming):
        if outgoing is not None:
            self.births.pop(id(outgoing))
        self.births[id(incoming)] = self.before_offer

    def diagnostics(self, step, drift_start):
        """Return age statistics after step observed samples; None if empty."""
        births = list(self.births.values())
        return {
            'reservoir_count': len(births),
            'old_fraction': float(np.mean(np.array(births) < drift_start)) if births else None,
            'mean_age': float(np.mean(step - np.array(births))) if births else None,
        }


def make_stream(samples, dimensions, seed, scenario):
    """Return normalized Gaussian X, labels and known drift metadata.

    A: sign(X @ teacher), B: the opposite labeling rule. In gradual drift,
    Bernoulli mixture probability increases linearly over 20% of the stream.
    This is artificial conditional/concept drift, not a natural benchmark.
    All scenarios share features and old labels for a given seed.
    """
    if samples < 100 or dimensions < 2 or scenario not in ('none', 'abrupt', 'gradual'):
        raise ValueError('Need samples >= 100, dimensions >= 2 and valid scenario')
    rng = np.random.default_rng(seed)
    teacher = rng.normal(size=dimensions)
    teacher /= np.linalg.norm(teacher)
    X = rng.normal(size=(samples, dimensions))
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    old_y = np.where(X @ teacher >= 0, 1, -1)
    start = samples // 2
    end = start if scenario != 'gradual' else start + samples // 5
    probability = np.zeros(samples)
    if scenario == 'abrupt':
        probability[start:] = 1
    elif scenario == 'gradual':
        probability[start:end] = np.linspace(0, 1, end - start, endpoint=False)
        probability[end:] = 1
    use_new = rng.random(samples) < probability
    y = np.where(use_new, -old_y, old_y)
    meta = dict(scenario=scenario, drift_start=start, drift_end=end,
                generator='unit-normalized Gaussian; antipodal linear teachers',
                artificial=True, drift_present=scenario != 'none',
                stream_sha256=hashlib.sha256(X.tobytes() + y.tobytes()).hexdigest())
    return X, y, meta


def rolling_accuracy(correct, window):
    """Return trailing-window accuracies; first window-1 entries are NaN."""
    correct = np.asarray(correct, dtype=float)
    out = np.full(len(correct), np.nan)
    if window < 1:
        raise ValueError('window must be positive')
    if len(correct) >= window:
        sums = np.r_[0., np.cumsum(correct)]
        out[window - 1:] = (sums[window:] - sums[:-window]) / window
    return out


def recovery_samples(curve, drift_end, window, threshold, sustain):
    """Return samples after drift_end until sustain valid windows exceed threshold.

    Only windows entirely after the transition qualify. Returns None if no
    qualifying sequence occurs before the finite stream ends (right censored).
    """
    streak = 0
    for i in range(drift_end + window - 1, len(curve)):
        streak = streak + 1 if np.isfinite(curve[i]) and curve[i] >= threshold else 0
        if streak == sustain:
            return i + 1 - drift_end
    return None


def build_models(dimensions, learner, seed, K, C_err, eta, lambda_, gamma):
    """Return five fresh models sharing base hyperparameters, not mutable state."""
    def base():
        return PAC(dimensions, C_err=C_err) if learner == 'pac' else FSOL(dimensions, eta=eta, lambda_=lambda_)
    models = {'base': base(), 'ema': ExponentialAverageEnsemble(base(), gamma=gamma),
              'moving-average': MovingAverageEnsemble(base(), K=K)}
    for weighting in ('standard', 'exponential'):
        model = WAT(base(), K=K, weighting=weighting, averaging='simple', seed=seed + 200000)
        model.reservoir = AgeReservoir(K, weighting, seed + 200000)
        models['wat-' + weighting] = model
    return models


def evaluate(models, X, y, meta, window=100, every=50, threshold=.8, sustain=100):
    """Return per-method summaries and checkpoint rows; predict BEFORE update.

    Track active-vector birth after every aggressive update, including samples
    whose outgoing candidate was rejected. An empty reservoir has no old fraction.
    No terminal candidate is flushed, matching the existing WAT implementation.
    """
    if len(X) != len(y) or not 0 < meta['drift_start'] <= meta['drift_end'] < len(y):
        raise ValueError('Need aligned stream and nonempty pre/post segments')
    correct = {name: [] for name in models}
    births = {name: 0 for name in models}
    curves = []
    for i, (x, label) in enumerate(zip(X, y)):
        for name, model in models.items():
            score = float(x @ model.get_weights())
            correct[name].append(int((1 if score >= 0 else -1) == label))
            if isinstance(model, WAT):
                aggressive = model.base_learner.loss(x, int(label)) > 0
                model.reservoir.before_offer = births[name]
                model.update(x, int(label))
                if aggressive:
                    births[name] = i + 1
            else:
                model.update(x, int(label))
            if (i + 1) % every == 0 or i + 1 == len(y):
                row = dict(step=i + 1, method=name,
                           rolling_accuracy=float(np.mean(correct[name][-window:])) if i + 1 >= window else None,
                           reservoir_count=None, old_fraction=None, mean_age=None)
                if isinstance(model, WAT):
                    row.update(model.reservoir.diagnostics(i + 1, meta['drift_start']))
                curves.append(row)
    summaries = []
    start, end = meta['drift_start'], meta['drift_end']
    for name, values in correct.items():
        curve = rolling_accuracy(values, window)
        recovered = recovery_samples(curve, end, window, threshold, sustain) if meta['drift_present'] else None
        summaries.append(dict(
            method=name, accuracy=float(np.mean(values)),
            pre_accuracy=float(np.mean(values[:start])),
            post_accuracy=float(np.mean(values[end:])),
            early_post_accuracy=float(np.mean(values[end:end + min(500, len(y)-end)])),
            recovery_samples=recovered,
            recovery_censored=bool(meta['drift_present'] and recovered is None),
            recovery_applicable=meta['drift_present'],
            recovery_observation_samples=len(y)-end,
        ))
    return summaries, curves


def write_csv(path, rows):
    """Write nonempty homogeneous dictionaries as UTF-8 CSV; return None."""
    with Path(path).open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def make_plot(rows, output):
    """Save seed-mean accuracy with +/- one SD, SVG and PNG 300 DPI.

    One-seed smoke has no uncertainty band. All plotted values are measured
    causal checkpoint accuracies; the seed count is in each panel title.
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    scenarios = sorted({r['scenario'] for r in rows})
    learners = sorted({r['learner'] for r in rows})
    fig, axes = plt.subplots(len(learners), len(scenarios), squeeze=False,
                             figsize=(5 * len(scenarios), 3.4 * len(learners)))
    for i, learner in enumerate(learners):
        for j, scenario in enumerate(scenarios):
            ax = axes[i, j]
            subset = [r for r in rows if r['learner'] == learner and r['scenario'] == scenario]
            for method in METHODS:
                group = [r for r in subset if r['method'] == method and r['rolling_accuracy'] is not None]
                steps = sorted({r['step'] for r in group})
                values = [np.array([r['rolling_accuracy'] for r in group if r['step'] == s]) for s in steps]
                mean = np.array([v.mean() for v in values])
                line, = ax.plot(steps, mean, label=method)
                if values and len(values[0]) > 1:
                    sd = np.array([v.std(ddof=1) for v in values])
                    ax.fill_between(steps, np.maximum(0, mean-sd), np.minimum(1, mean+sd),
                                    color=line.get_color(), alpha=.12)
            if scenario != 'none':
                start, end = subset[0]['drift_start'], subset[0]['drift_end']
                ax.axvline(start, color='black', linestyle='--', lw=1)
                if end > start:
                    ax.axvspan(start, end, color='grey', alpha=.1)
            ax.set(title=f"{learner.upper()} / {scenario} / {len({r['seed'] for r in subset})} seeds",
                   xlabel='Observed samples', ylabel='Prequential rolling accuracy', ylim=(0,1))
    axes[0, 0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(Path(output)/'drift_accuracy.svg')
    fig.savefig(Path(output)/'drift_accuracy.png', dpi=300)
    plt.close(fig)


def main(argv=None):
    """Parse CLI, run paired synthetic trials and save evidence; return None.

    --smoke forces local disabled tracking. Non-smoke needs explicit online
    tracking. W&B failures propagate; local files do not imply reportable results.
    """
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', required=True)
    p.add_argument('--smoke', action='store_true')
    p.add_argument('--wandb-mode', choices=['disabled','online'], default='disabled')
    p.add_argument('--wandb-entity')
    p.add_argument('--samples', type=int, default=6000)
    p.add_argument('--dimensions', type=int, default=20)
    p.add_argument('--K', type=int, default=64)
    p.add_argument('--C-err', type=float, default=1)
    p.add_argument('--eta', type=float, default=1)
    p.add_argument('--lambda', dest='lambda_', type=float, default=.5)
    p.add_argument('--gamma', type=float, default=.9)
    p.add_argument('--window', type=int, default=100)
    p.add_argument('--every', type=int, default=50)
    p.add_argument('--threshold', type=float, default=.8)
    p.add_argument('--sustain', type=int, default=100)
    args = p.parse_args(argv)
    if args.smoke and args.wandb_mode != 'disabled':
        p.error('--smoke is local only')
    if not args.smoke and (args.wandb_mode != 'online' or not args.wandb_entity):
        p.error('Non-smoke requires --wandb-mode online --wandb-entity YOUR_ENTITY')
    if args.every < 1 or args.window < 1 or args.sustain < 1 or not 0 < args.threshold <= 1:
        p.error('Invalid checkpoint/recovery configuration')
    samples = 1200 if args.smoke else args.samples
    seeds = [42] if args.smoke else list(range(42,47))
    if args.window + args.sustain - 1 > samples * .3:
        p.error('Stream too short for post-transition recovery protocol')
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=False)
    environment = dict(python=platform.python_version(), platform=platform.platform(),
                       versions={k: importlib.metadata.version(k) for k in ('numpy','scipy','scikit-learn','matplotlib')},
                       git_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                       git_dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()),
                       source_sha256={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest()
                                      for folder in ('src','experiments')
                                      for f in sorted((ROOT/folder).rglob('*.py'))},
                       scope='synthetic W1 starter only; w8a and sst2 NOT implemented')
    (out/'environment.json').write_text(json.dumps(environment,indent=2),encoding='utf-8')
    all_summaries, all_curves = [], []
    for learner in ('pac','fsol'):
        for scenario in ('none','abrupt','gradual'):
            for seed in seeds:
                X, y, meta = make_stream(samples,args.dimensions,seed,scenario)
                config = dict(vars(args), learner=learner, seed=seed, samples=samples, data=meta,
                              seeds=seeds, ema_convention='gamma weights CURRENT vector (repo Appendix D)',
                              averaging='simple', evidence='development_local' if args.smoke else 'synthetic_only')
                trial = out / f'{learner}-{scenario}-{seed}'
                trial.mkdir()
                (trial/'config.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
                models = build_models(args.dimensions,learner,seed,args.K,args.C_err,args.eta,args.lambda_,args.gamma)
                summary, curves = evaluate(models,X,y,meta,args.window,args.every,args.threshold,args.sustain)
                write_csv(trial/'checkpoints.csv',curves)
                (trial/'metrics.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
                url = ''
                if args.wandb_mode == 'online':
                    import wandb
                    run = wandb.init(project='wrs-reproduction-group8',entity=args.wandb_entity,
                                     config=dict(config,environment=environment),job_type='drift',
                                     tags=['lab2-empirical-demo','weakness-drift','synthetic'])
                    try:
                        for step in sorted({r['step'] for r in curves}):
                            values = {'train_step':step}
                            for row in (r for r in curves if r['step']==step):
                                for key in ('rolling_accuracy','old_fraction','mean_age','reservoir_count'):
                                    if row[key] is not None:
                                        values[row['method']+'/'+key] = row[key]
                            run.log(values)
                        for row in summary:
                            for key,value in row.items():
                                if key != 'method' and value is not None:
                                    run.summary[row['method']+'/'+key] = value
                        artifact = wandb.Artifact('drift-evidence-'+run.id,type='evaluation')
                        for path in [trial/'config.json',trial/'checkpoints.csv',trial/'metrics.json',out/'environment.json']:
                            artifact.add_file(str(path))
                        run.log_artifact(artifact)
                        url = run.url
                        run.finish()
                    except BaseException:
                        run.finish(exit_code=1)
                        raise
                common = dict(learner=learner,scenario=scenario,seed=seed,
                              drift_start=meta['drift_start'],drift_end=meta['drift_end'],
                              stream_sha256=meta['stream_sha256'],wandb_url=url,
                              status='development_local' if args.smoke else 'completed_online')
                all_summaries.extend(dict(common,**r) for r in summary)
                all_curves.extend(dict(common,**r) for r in curves)
                write_csv(out/'drift_summary.csv',all_summaries)
                write_csv(out/'drift_curves.csv',all_curves)
                print(f'{learner} / {scenario} / seed {seed}: saved',flush=True)
    make_plot(all_curves,out)
    print('Done. Synthetic only. Local smoke is NOT W&B evidence.')


if __name__ == '__main__':
    main()
