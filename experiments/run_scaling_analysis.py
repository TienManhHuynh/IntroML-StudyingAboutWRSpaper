"""W2: isolated-process scaling benchmark; local smoke or online W&B evidence.

Example: python experiments/run_scaling_analysis.py --smoke --output results/lab2/smoke-w2
Full sweep: omit --smoke, specify --wandb-mode online and --wandb-entity.
Full runs require wandb login and HF downloads; no silent offline fallback.
"""
import argparse
import csv
import hashlib
import itertools
import json
import multiprocessing as mp
import os
from pathlib import Path
import platform
import subprocess
import sys
import threading
import time
import tracemalloc
from concurrent.futures import ProcessPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import numpy as np
import psutil
from scipy import sparse
from src.data.loader import load_dataset
from src.models.pac import PAC
from src.wat.wat import WAT
from src.wat.incremental import IncrementalSumWAT
from experiments.run_ablations import ExponentialAverageEnsemble


def make_data(config):
    """Return train stream, query batch and provenance for synthetic or hosted data."""
    n, seed = config['samples'], config['seed']
    if config['dataset'] == 'synthetic':
        rng = np.random.default_rng(seed)
        X = sparse.random(n + 16, config['D'], density=min(16/config['D'], 1),
                          random_state=rng, format='csr')
        X.data = rng.normal(size=len(X.data))
        y = rng.choice([-1, 1], size=n)
        return X[:n], y, X[n:], {'generator': 'sparse Gaussian iid random labels',
                                  'density': min(16/config['D'], 1), 'seed': seed}
    bundle = load_dataset(config['dataset'], seed=seed)
    return (bundle.X_train[:n], bundle.y_train[:n], bundle.X_test[:16],
            dict(bundle.metadata, workload='first N train rows after seeded split',
                 training_rows_used=min(n, len(bundle.y_train))))


def benchmark(config):
    """Run one isolated workload; return timings, traced peak, sampled RSS and state bytes.

    Data loading precedes measurement. tracemalloc measures allocations, not RSS.
    Query workload is identical across methods. No accuracy-quality claim is made.
    """
    X, y, query, provenance = make_data(config)
    rows = [X.getrow(i) for i in range(len(y))]
    provenance['stream_sha256'] = hashlib.sha256(
        X.indptr.tobytes() + X.indices.tobytes() + X.data.tobytes() + y.tobytes()).hexdigest()
    base = PAC(X.shape[1], C_err=1)
    kind = config['method']
    if kind == 'ema':
        model = ExponentialAverageEnsemble(base, gamma=.9)
    else:
        cls = WAT if kind == 'wat' else IncrementalSumWAT
        model = cls(base, K=config['K'], seed=config['seed'] + 200000)
    proc = psutil.Process()
    baseline_rss = proc.memory_info().rss
    peak_rss = [baseline_rss]
    stop = threading.Event()

    def sample_rss():
        while not stop.wait(.005):
            peak_rss[0] = max(peak_rss[0], proc.memory_info().rss)

    monitor = threading.Thread(target=sample_rss, daemon=True)
    monitor.start()
    tracemalloc.start()
    update_s = aggregate_s = dot_s = 0.
    predictions = 0
    started = time.perf_counter()
    try:
        for i, (x, label) in enumerate(zip(rows, y), 1):
            t = time.perf_counter()
            model.update(x, int(label))
            update_s += time.perf_counter() - t
            if i % config['predict_every'] == 0:
                t = time.perf_counter()
                w = model.get_weights()
                aggregate_s += time.perf_counter() - t
                t = time.perf_counter()
                np.where(np.asarray(query @ w).reshape(-1) >= 0, 1, -1)
                dot_s += time.perf_counter() - t
                predictions += 1
        elapsed = time.perf_counter() - started
        _, traced_peak = tracemalloc.get_traced_memory()
        peak_rss[0] = max(peak_rss[0], proc.memory_info().rss)
    finally:
        tracemalloc.stop()
        stop.set()
        monitor.join()
    reservoir = getattr(model, 'reservoir', None)
    resident = sum(e[2].weights.nbytes for e in reservoir._heap) if reservoir is not None else 0
    extra = sum(a.nbytes for a in (getattr(reservoir, '_sum', None),
                                  getattr(reservoir, '_zeros', None)) if a is not None)
    ema_bytes = model._ema.nbytes if kind == 'ema' and model._ema is not None else 0
    return dict(config, D=X.shape[1], P=predictions, n_train=len(y), query_batch=query.shape[0],
                update_s=update_s, aggregate_s=aggregate_s, dot_s=dot_s,
                inference_s=aggregate_s+dot_s, wall_s=elapsed,
                traced_peak_bytes=traced_peak, rss_baseline_bytes=baseline_rss,
                rss_peak_bytes=peak_rss[0], resident_bytes=resident,
                accumulator_bytes=extra, ema_bytes=ema_bytes,
                resident_count=len(reservoir) if reservoir is not None else 0,
                provenance=provenance)


def run_suite(output, smoke=False, mode='online', entity=None):
    """Execute fresh worker per run, save raw evidence and CSV; online errors propagate."""
    if not smoke and mode != 'online':
        raise ValueError('Full evidence requires online tracking; use --smoke for local development')
    if mode == 'online':
        import wandb
        from dotenv import load_dotenv
        load_dotenv(ROOT / '.env')
        if not wandb.api.api_key:
            raise RuntimeError('Authenticate first with wandb login; no offline fallback')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    commit = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(['git', 'status', '--porcelain'], cwd=ROOT, capture_output=True, text=True).stdout.strip())
    environment = {'python': platform.python_version(), 'platform': platform.platform(),
                   'numpy': np.__version__, 'git_commit': commit, 'dirty': dirty,
                   'timing_policy': 'tracemalloc enabled; 5ms sampled process RSS; load excluded',
                   'scope': 'mechanism scaling workload, not full paper reproduction'}
    (output/'environment.json').write_text(json.dumps(environment, indent=2), encoding='utf-8')
    configurations = []
    workloads = [('synthetic', 300)] if smoke else [('synthetic', d) for d in (300,4096,16384)] + [('w8a',None),('real-sim',None)]
    for (dataset, D), K, interval, seed in itertools.product(
            workloads, (1,4) if smoke else (1,4,16,64,256), (1,32), (42,) if smoke else range(42,47)):
        for method in ('wat','incremental','ema'):
            if method == 'ema' and K != 1:
                continue  # EMA has no K: do not count identical runs five times.
            configurations.append(dict(dataset=dataset,D=D,K=K,method=method,seed=seed,
                                       predict_every=interval,samples=96 if smoke else 1024))
    records = []
    for index, config in enumerate(configurations):
        try:
            with ProcessPoolExecutor(max_workers=1, mp_context=mp.get_context('spawn')) as pool:
                row = pool.submit(benchmark, config).result()
            row.update(status='development_local' if smoke else 'completed_online',wandb_url='',
                       reportable=False)
            if mode == 'online':
                run = wandb.init(project='wrs-reproduction-group8',entity=entity,
                                 job_type='scaling',config=dict(config,environment=environment),
                                 tags=['lab2-empirical-demo','weakness-scaling'] + (['smoke-test'] if smoke else []))
                try:
                    run.log({k:v for k,v in row.items() if isinstance(v,(int,float))})
                    run.summary['data_provenance'] = row['provenance']
                    row['wandb_url'] = run.url
                    run.finish()
                except BaseException:
                    run.finish(exit_code=1)
                    raise
            (output/f'run-{index:04d}.json').write_text(json.dumps(row,indent=2),encoding='utf-8')
            records.append({k:v for k,v in row.items() if k != 'provenance'})
            with (output/'scaling_summary.csv').open('w',newline='',encoding='utf-8') as f:
                writer=csv.DictWriter(f,fieldnames=list(records[0]))
                writer.writeheader();writer.writerows(records)
        except BaseException as exc:
            (output/f'failed-{index:04d}.json').write_text(json.dumps(dict(config,error=str(exc))),encoding='utf-8')
            raise
    return records


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True)
    parser.add_argument('--smoke',action='store_true')
    parser.add_argument('--wandb-mode',choices=['disabled','online'],default='online')
    parser.add_argument('--wandb-entity')
    args=parser.parse_args()
    run_suite(args.output,args.smoke,args.wandb_mode,args.wandb_entity)
