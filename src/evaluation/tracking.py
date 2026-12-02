"""Explicit W&B logging, with local evidence preserved if remote tracking fails."""
import json
import os
from pathlib import Path


def _normalize_tags(tags):
    """Validate and deduplicate optional W&B run tags while preserving order."""
    if tags is None:
        return None
    if isinstance(tags, str):
        raise ValueError('tags must be an iterable of non-empty strings, not a bare string')
    normalized = []
    seen = set()
    for tag in tags:
        if not isinstance(tag, str) or not tag.strip():
            raise ValueError('Each W&B tag must be a non-empty string')
        clean = tag.strip()
        if clean not in seen:
            seen.add(clean)
            normalized.append(clean)
    return normalized


def track_run(config, checkpoints, metrics, output, mode='disabled', project=None, entity=None, tags=None, artifact_files=None):
    """Log one paired experiment to W&B and return URL only for online runs.

    Parameters: serializable config, checkpoint rows, metrics mapping, output directory,
    mode (disabled/offline/online), project, optional entity, optional iterable of
    string tags (for example Lab 2 tags), and optional artifact filenames. No dataset is uploaded.
    Returns: online run URL, or None for disabled/offline. Errors propagate to the runner.
    """
    if mode not in ('disabled', 'offline', 'online'):
        raise ValueError('Invalid W&B mode')
    normalized_tags = _normalize_tags(tags)
    if mode == 'disabled':
        return None
    if not project:
        raise ValueError('A W&B project is required for tracking')
    root = Path(__file__).resolve().parents[2] / 'wandb'
    for variable, folder in (('WANDB_DIR','runs'),('WANDB_DATA_DIR','data'),('WANDB_CACHE_DIR','cache'),('WANDB_CONFIG_DIR','config')):
        path = root / folder
        path.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault(variable, str(path))
    import wandb
    init_kwargs = dict(project=project, entity=entity, mode=mode, config=config, job_type=config['experiment'], reinit='finish_previous')
    if normalized_tags:
        init_kwargs['tags'] = normalized_tags
    run = wandb.init(**init_kwargs)
    try:
        for step in sorted({row['step'] for row in checkpoints}):
            row_metrics = {'train_step': step}
            for row in (r for r in checkpoints if r['step'] == step):
                for key, value in row.items():
                    if key in ('step', 'model') or value is None or isinstance(value, bool):
                        continue
                    if isinstance(value, (int, float)):
                        row_metrics[row['model'] + '/' + key] = value
            run.log(row_metrics)
        for model, summary in metrics.items():
            for key, value in summary.items():
                run.summary[model + '/' + key] = value
        artifact = wandb.Artifact('experiment-evidence-' + run.id, type='evaluation')
        files = ('config.json', 'environment.json', 'checkpoints.csv', 'metrics.json', 'split-indices.npz') if artifact_files is None else tuple(artifact_files)
        for name in files:
            artifact.add_file(str(Path(output) / name))
        run.log_artifact(artifact)
        url = run.url if mode == 'online' else None
        run.finish()
        return url
    except BaseException:
        run.finish(exit_code=1)
        raise
