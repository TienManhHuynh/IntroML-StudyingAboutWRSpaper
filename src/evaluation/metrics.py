"""Metrics for paired online-learning trajectories (paper Section 4 / Appendix B)."""
import numpy as np


def accuracy(y_true, y_pred):
    """Return correct-label fraction for equally sized, nonempty 1D label arrays."""
    truth, pred = np.asarray(y_true), np.asarray(y_pred)
    if truth.ndim != 1 or truth.shape != pred.shape or not truth.size:
        raise ValueError("Accuracy requires nonempty, equally sized 1D arrays")
    if not np.isin(truth, [-1, 1]).all() or not np.isin(pred, [-1, 1]).all():
        raise ValueError("Labels must be -1 or +1")
    return float(np.mean(truth == pred))


def sparsity(weights, zero_tolerance=0.0):
    """Return fraction of zero coordinates in finite 1D model weights; default exact zero."""
    w = np.asarray(weights)
    if w.ndim != 1 or not w.size or not np.isfinite(w).all() or not np.isfinite(zero_tolerance) or zero_tolerance < 0:
        raise ValueError("Expected a nonempty finite vector and nonnegative tolerance")
    return float(np.mean(np.abs(w) <= zero_tolerance))


def relative_oracle_performance(base_accuracy, method_accuracy):
    """Return mean(maximum.accumulate(base)-method) on one shared logging grid.

    Parameters: baseline and method checkpoint accuracy arrays in [0,1].
    Returns: float ROP; negative values are valid. This is the Appendix B.3 proxy.
    """
    base, method = np.asarray(base_accuracy, dtype=float), np.asarray(method_accuracy, dtype=float)
    if base.ndim != 1 or not base.size or base.shape != method.shape:
        raise ValueError("ROP requires aligned nonempty checkpoint arrays")
    if not all(np.isfinite(x).all() and ((x >= 0) & (x <= 1)).all() for x in (base, method)):
        raise ValueError("Accuracy fractions must be finite and in [0,1]")
    return float(np.mean(np.maximum.accumulate(base) - method))


def checkpoint_steps(n_train, target=200):
    """Return distinct initial/final and near-even integer checkpoint steps for a pass."""
    if n_train <= 0 or target <= 0:
        raise ValueError("Training size and checkpoint target must be positive")
    return np.unique(np.linspace(0, n_train, min(n_train, target) + 1, dtype=int))


def deviation(paper_value, reproduced_value, near_zero=1e-12):
    """Return signed absolute delta and relative percent; relative is None near zero."""
    if not np.isfinite([paper_value, reproduced_value]).all():
        raise ValueError("Cannot compare non-finite values")
    delta = float(reproduced_value - paper_value)
    return {"delta": delta, "relative_percent": None if abs(paper_value) <= near_zero else 100 * delta / abs(paper_value)}


def _validate_binary_pair(y_true, y_pred):
    """Validate equally sized nonempty 1D {-1, +1} label arrays."""
    truth, pred = np.asarray(y_true), np.asarray(y_pred)
    if truth.ndim != 1 or truth.shape != pred.shape or not truth.size:
        raise ValueError("Metrics require nonempty, equally sized 1D arrays")
    if not np.isin(truth, [-1, 1]).all() or not np.isin(pred, [-1, 1]).all():
        raise ValueError("Labels must be -1 or +1")
    return truth, pred


def class_recall(y_true, y_pred, label):
    """Return recall for a binary class in {-1, +1}, or None when absent in y_true."""
    if isinstance(label, bool) or label not in (-1, 1):
        raise ValueError("label must be -1 or +1")
    truth, pred = _validate_binary_pair(y_true, y_pred)
    mask = truth == label
    if not mask.any():
        return None
    return float(np.mean(pred[mask] == label))


def balanced_accuracy(y_true, y_pred):
    """Return unweighted mean recall across {-1, +1}; requires both classes in y_true."""
    truth, pred = _validate_binary_pair(y_true, y_pred)
    recall_pos = class_recall(truth, pred, 1)
    recall_neg = class_recall(truth, pred, -1)
    if recall_pos is None or recall_neg is None:
        raise ValueError("Balanced accuracy requires both -1 and +1 classes in y_true")
    return 0.5 * (recall_pos + recall_neg)


def minority_recall(y_true, y_pred, minority_label=None):
    """Return recall of the minority class (fewer samples in y_true; ties break to +1)."""
    truth, pred = _validate_binary_pair(y_true, y_pred)
    if minority_label is None:
        n_pos = int(np.sum(truth == 1))
        n_neg = int(np.sum(truth == -1))
        minority_label = 1 if n_pos <= n_neg else -1
    recall = class_recall(truth, pred, minority_label)
    if recall is None:
        raise ValueError("Minority class has zero samples in y_true")
    return recall
