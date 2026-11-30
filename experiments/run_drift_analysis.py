"""W1 v2: paired Gaussian/hosted-data streams, causal evaluation and reservoir-age diagnostics.

Local development:
  python experiments/run_drift_analysis.py --smoke --output results/lab2/drift-smoke
Five-seed evidence (specify --datasets synthetic w8a sst2 for all three):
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


def label_drift(y, scenario, seed):
    """Return labels, flip mask and schedule for known artificial concept drift.

    Parameters: binary labels, none/abrupt/gradual, independent schedule seed.
    Returns: copied labels, Boolean mask, schedule metadata. A and B use
    opposite label semantics; gradual is a probabilistic mixture, not label noise
    claimed as a natural change in the original dataset.
    """
    if scenario not in ('none', 'abrupt', 'gradual') or len(y) < 100:
        raise ValueError('Need >=100 binary samples and valid scenario')
    y = np.asarray(y)
    if not np.isin(y, [-1, 1]).all():
        raise ValueError('Labels must be -1/+1')
    n = len(y)
    start = n // 2
    end = start + n // 5 if scenario == 'gradual' else start
    probability = np.zeros(n)
    if scenario == 'abrupt':
        probability[start:] = 1
    elif scenario == 'gradual':
        probability[start:end] = np.linspace(0, 1, end-start, endpoint=False)
        probability[end:] = 1
    mask = np.random.default_rng(seed).random(n) < probability
    return np.where(mask, -y, y), mask, dict(
        scenario=scenario, drift_start=start, drift_end=end, artificial=True,
        drift_present=scenario != 'none', drift_type='artificial label-semantic inversion')


def stream_hash(X, y):
    """Hash shape and actual dense/CSR feature and label buffers; return hex digest."""
    from scipy import sparse
    h = hashlib.sha256(np.asarray(X.shape, dtype='<i8').tobytes())
    if sparse.issparse(X):
        for arr in (X.indptr, X.indices, X.data):
            h.update(arr.tobytes())
    else:
        h.update(np.asarray(X).tobytes())
    h.update(np.asarray(y).tobytes())
    return h.hexdigest()


def make_stream(samples, dimensions, seed, scenario):
    """Return normalized Gaussian stream and known artificial drift metadata."""
    if samples < 100 or dimensions < 2:
        raise ValueError('Need samples >=100, dimensions >=2')
    rng = np.random.default_rng(seed)
    teacher = rng.normal(size=dimensions)
    teacher /= np.linalg.norm(teacher)
    X = rng.normal(size=(samples, dimensions))
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    y = np.where(X @ teacher >= 0, 1, -1)
    # Retain Starter v1 RNG schedule, so its smoke trajectories remain comparable.
    mask_seed_state = rng.bit_generator.state
    start = samples // 2
    end = start + samples // 5 if scenario == 'gradual' else start
    probability = np.zeros(samples)
    if scenario not in ('none','abrupt','gradual'):
        raise ValueError('Invalid scenario')
    if scenario == 'abrupt':
        probability[start:] = 1
    elif scenario == 'gradual':
        probability[start:end] = np.linspace(0,1,end-start,endpoint=False)
        probability[end:] = 1
    mask = rng.random(samples) < probability
    y = np.where(mask,-y,y)
    return X, y, dict(dataset='synthetic', scenario=scenario, drift_start=start,
                     drift_end=end, artificial=True, drift_present=scenario!='none',
                     drift_type='artificial label-semantic inversion',
                     generator='unit-normalized Gaussian; antipodal linear teachers',
                     stream_sha256=stream_hash(X,y), schedule_rng_state=mask_seed_state)


def prepare_real_stream(dataset, seed, samples, sources):
    """Return CSR X, old labels, original source indices and loader provenance.

    Vocabulary is fitted ONLY on loader training partition. The OTHER partition
    supplies the prequential stream, so vocabulary never sees future stream text.
    That held-out partition is consumed online and is NOT a final untouched test
    set. Take first N rows in seeded loader order, no repeats, L2 normalize rows.
    """
    from scipy import sparse
    from sklearn.preprocessing import normalize
    from src.data.loader import load_dataset
    bundle = load_dataset(dataset, seed=seed, source_file=sources)
    if samples > len(bundle.y_test):
        raise ValueError(f'{dataset}: requested {samples}, held-out pool has {len(bundle.y_test)}')
    X = sparse.csr_matrix(normalize(bundle.X_test[:samples], norm='l2', copy=True))
    X.sum_duplicates()
    X.sort_indices()
    y = np.asarray(bundle.y_test[:samples], dtype=np.int8).copy()
    indices = np.asarray(bundle.test_indices[:samples]).copy()
    meta = dict(bundle.metadata, stream_partition='loader held-out partition; online consumed',
                preprocessing_w1='L2 rows; text vocabulary fitted outside stream',
                rows_used=samples, stream_order='first N rows of seeded held-out order',
                stream_indices_sha256=hashlib.sha256(indices.tobytes()).hexdigest())
    return X, y, indices, meta


def balanced_score(correct, labels):
    """Mean of recalls for both classes; return None if either class is absent."""
    correct, labels = np.asarray(correct), np.asarray(labels)
    if not np.any(labels==1) or not np.any(labels==-1):
        return None
    return float((correct[labels==1].mean()+correct[labels==-1].mean())/2)


def rolling_balanced_accuracy(correct, labels, window):
    """Return per-sample balanced accuracy; NaN for missing class/full-window."""
    labels = np.asarray(labels)
    pos = labels==1
    counts = rolling_accuracy(pos,window)*window
    tp = rolling_accuracy(np.asarray(correct)*pos,window)*window
    tn = rolling_accuracy(np.asarray(correct)*(~pos),window)*window
    out = np.full(len(labels),np.nan)
    good = (counts>0) & (counts<window)
    out[good] = .5*(tp[good]/counts[good]+tn[good]/(window-counts[good]))
    return out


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


def evaluate(models, X, y, meta, window=100, every=50, threshold=.8, sustain=100, recovery_metric='accuracy'):
    """Return per-method summaries and checkpoint rows; predict BEFORE update.

    Track active-vector birth after every aggressive update, including samples
    whose outgoing candidate was rejected. An empty reservoir has no old fraction.
    No terminal candidate is flushed, matching the existing WAT implementation.
    """
    if X.shape[0] != len(y) or not 0 < meta['drift_start'] <= meta['drift_end'] < len(y):
        raise ValueError('Need aligned stream and nonempty pre/post segments')
    correct = {name: [] for name in models}
    births = {name: 0 for name in models}
    curves = []
    for i, (x, label) in enumerate(zip(X, y)):
        for name, model in models.items():
            score = np.asarray(x @ model.get_weights()).item()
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
                           rolling_balanced_accuracy=balanced_score(correct[name][-window:],y[max(0,i+1-window):i+1]) if i+1>=window else None,
                           positive_fraction=float(np.mean(y[max(0,i+1-window):i+1]==1)),
                           reservoir_count=None, old_fraction=None, mean_age=None)
                if isinstance(model, WAT):
                    row.update(model.reservoir.diagnostics(i + 1, meta['drift_start']))
                curves.append(row)
    summaries = []
    start, end = meta['drift_start'], meta['drift_end']
    for name, values in correct.items():
        if recovery_metric not in ('accuracy','balanced_accuracy'):
            raise ValueError('Invalid recovery metric')
        curve = (rolling_accuracy(values, window) if recovery_metric=='accuracy'
                 else rolling_balanced_accuracy(values,y,window))
        recovered = recovery_samples(curve, end, window, threshold, sustain) if meta['drift_present'] else None
        summaries.append(dict(
            method=name, recovery_metric=recovery_metric,
            pre_balanced_accuracy=balanced_score(values[:start],y[:start]),
            post_balanced_accuracy=balanced_score(values[end:],y[end:]),
            post_positive_fraction=float(np.mean(y[end:]==1)),
            recovery_valid_window_count=int(np.isfinite(curve[end+window-1:]).sum()),
            accuracy=float(np.mean(values)),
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


def make_plot(rows, output, metric='rolling_accuracy'):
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
                group = [r for r in subset if r['method'] == method and r[metric] is not None]
                steps = sorted({r['step'] for r in group})
                values = [np.array([r[metric] for r in group if r['step'] == s]) for s in steps]
                mean = np.array([v.mean() for v in values])
                line, = ax.plot(steps, mean, label=method)
                if any(len(v)>1 for v in values):
                    sd = np.array([v.std(ddof=1) if len(v)>1 else np.nan for v in values])
                    ax.fill_between(steps, np.maximum(0, mean-sd), np.minimum(1, mean+sd),
                                    color=line.get_color(), alpha=.12)
            if scenario != 'none':
                start, end = subset[0]['drift_start'], subset[0]['drift_end']
                ax.axvline(start, color='black', linestyle='--', lw=1)
                if end > start:
                    ax.axvspan(start, end, color='grey', alpha=.1)
            ax.set(title=f"{learner.upper()} / {scenario} / {len({r['seed'] for r in subset})} seeds",
                   xlabel='Observed samples', ylabel=metric.replace('_',' '), ylim=(0,1))
    handles = [plt.Line2D([],[],color=f'C{i}',label=method)
               for i,method in enumerate(METHODS)]
    fig.legend(handles=handles,loc='lower center',ncol=5,fontsize=8)
    fig.subplots_adjust(bottom=.15)
    fig.tight_layout(rect=(0,.07,1,1))
    fig.savefig(Path(output)/(metric+'.svg'))
    fig.savefig(Path(output)/(metric+'.png'), dpi=300)
    plt.close(fig)


def main(argv=None):
    """Parse CLI, run paired artificial-drift trials and save evidence; return None.

    --smoke forces local disabled tracking. Non-smoke needs explicit online
    tracking. W&B failures propagate; local files do not imply reportable results.
    """
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', required=True)
    p.add_argument('--datasets',nargs='+',choices=['synthetic','w8a','sst2'],default=['synthetic'])
    p.add_argument('--sources',default=str(ROOT/'configs/data_sources.json'))
    p.add_argument('--recovery-metric',choices=['accuracy','balanced_accuracy'],default='balanced_accuracy')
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
    if args.wandb_mode == 'online':
        from dotenv import load_dotenv
        import wandb
        load_dotenv(ROOT/'.env')
        if not wandb.api.api_key:
            p.error('Authenticate first using python -m wandb login')
    if len(set(args.datasets)) != len(args.datasets):
        p.error('Do not repeat datasets')
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=False)
    environment = dict(python=platform.python_version(), platform=platform.platform(),
                       versions={k: importlib.metadata.version(k) for k in ('numpy','scipy','scikit-learn','matplotlib')},
                       git_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                       git_dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()),
                       source_sha256={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest()
                                      for folder in ('src','experiments')
                                      for f in sorted((ROOT/folder).rglob('*.py'))},
                       scope='W1 Gaussian / artificial label drift on real features; not natural drift')
    (out/'environment.json').write_text(json.dumps(environment,indent=2),encoding='utf-8')
    all_summaries, all_curves = [], []
    for dataset in args.datasets:
        real_cache = {}
        for learner in ('pac','fsol'):
            for scenario in ('none','abrupt','gradual'):
                for seed in seeds:
                    if dataset=='synthetic':
                        X, y, meta = make_stream(samples,args.dimensions,seed,scenario)
                        indices = np.arange(samples)
                        mask = np.zeros(samples,dtype=bool)
                        _, original_y, _ = make_stream(samples,args.dimensions,seed,'none')
                        mask = y != original_y
                    else:
                        if seed not in real_cache:
                            print(f'Loading {dataset} seed {seed}...',flush=True)
                            real_cache[seed] = prepare_real_stream(dataset,seed,samples,args.sources)
                        X, original_y, indices, source_meta = real_cache[seed]
                        y, mask, schedule = label_drift(original_y,scenario,seed+100000)
                        meta = dict(schedule,dataset=dataset,source=source_meta,
                                    stream_sha256=stream_hash(X,y))
                    config = dict(vars(args), dataset=dataset, learner=learner, seed=seed, samples=samples, data=meta,
                                  seeds=seeds, ema_convention='gamma weights CURRENT vector (repo Appendix D)',
                                  averaging='simple', evidence='development_local' if args.smoke else 'online_requested')
                    trial = out / f'{dataset}-{learner}-{scenario}-{seed}'
                    trial.mkdir()
                    (trial/'config.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
                    np.savez_compressed(trial/'stream-indices.npz',source_indices=indices,flip_mask=mask)
                    models = build_models(X.shape[1],learner,seed,args.K,args.C_err,args.eta,args.lambda_,args.gamma)
                    summary, curves = evaluate(models,X,y,meta,args.window,args.every,args.threshold,args.sustain,args.recovery_metric)
                    write_csv(trial/'checkpoints.csv',curves)
                    (trial/'metrics.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
                    url = ''
                    if args.wandb_mode == 'online':
                        import wandb
                        run = wandb.init(project='wrs-reproduction-group8',entity=args.wandb_entity,
                                         config=dict(config,environment=environment),job_type='drift',
                                         tags=['lab2-empirical-demo','weakness-drift',dataset])
                        try:
                            for step in sorted({r['step'] for r in curves}):
                                values = {'train_step':step}
                                for row in (r for r in curves if r['step']==step):
                                    for key in ('rolling_accuracy','rolling_balanced_accuracy','positive_fraction','old_fraction','mean_age','reservoir_count'):
                                        if row[key] is not None:
                                            values[row['method']+'/'+key] = row[key]
                                run.log(values)
                            for row in summary:
                                for key,value in row.items():
                                    if key != 'method' and value is not None:
                                        run.summary[row['method']+'/'+key] = value
                            artifact = wandb.Artifact('drift-evidence-'+run.id,type='evaluation')
                            for path in [trial/'config.json',trial/'checkpoints.csv',trial/'metrics.json',trial/'stream-indices.npz',out/'environment.json']:
                                artifact.add_file(str(path))
                            run.log_artifact(artifact)
                            url = run.url
                            run.finish()
                        except BaseException:
                            run.finish(exit_code=1)
                            raise
                    common = dict(dataset=dataset,learner=learner,scenario=scenario,seed=seed,
                                  drift_start=meta['drift_start'],drift_end=meta['drift_end'],
                                  stream_sha256=meta['stream_sha256'],wandb_url=url,
                                  status='development_local' if args.smoke else 'completed_online')
                    all_summaries.extend(dict(common,**r) for r in summary)
                    all_curves.extend(dict(common,**r) for r in curves)
                    write_csv(out/'drift_summary.csv',all_summaries)
                    write_csv(out/'drift_curves.csv',all_curves)
                    print(f'{dataset} / {learner} / {scenario} / seed {seed}: saved',flush=True)
    for dataset in args.datasets:
        plot_dir = out/dataset
        plot_dir.mkdir()
        rows = [r for r in all_curves if r['dataset']==dataset]
        for metric in ('rolling_accuracy','rolling_balanced_accuracy','old_fraction'):
            make_plot(rows,plot_dir,metric)
    print('Done. Local smoke is NOT W&B evidence; real-data drift is artificial.')


if __name__ == '__main__':
    main()
