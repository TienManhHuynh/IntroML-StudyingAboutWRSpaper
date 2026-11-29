"""Running-sum WAT ablation; identical sampling, simple averaging only."""
import numpy as np
from .reservoir import WeightedReservoir
from .wat import WAT


class RunningSumReservoir(WeightedReservoir):
    """Maintain unweighted sum/zero counts on accepted insertions/replacements.

    Weighted averaging is intentionally excluded from this ablation. Sampling
    can use either standard or exponential weights without changing the sum.
    """

    def __init__(self, capacity, weighting="standard", seed=None):
        super().__init__(capacity, weighting, seed)
        self._sum = None
        self._zeros = None

    def _candidate_changed(self, outgoing, incoming):
        """Update O(D) accumulators from detached candidate vectors; return None."""
        if self._sum is None:
            self._sum = np.zeros_like(incoming.weights)
            self._zeros = np.zeros(incoming.weights.shape, dtype=np.int64)
        if outgoing is not None:
            self._sum -= outgoing.weights
            self._zeros -= outgoing.weights == 0
        self._sum += incoming.weights
        self._zeros += incoming.weights == 0

    def aggregate(self, averaging="simple", voting_zeroing=False):
        """Return copied simple mean in O(D), optionally applying exact VZ mask."""
        if averaging != "simple":
            raise ValueError("Running-sum ablation supports simple averaging only")
        if not len(self):
            raise ValueError("cannot aggregate an empty reservoir")
        result = self._sum / len(self)
        if voting_zeroing:
            result[self._zeros > len(self) / 2] = 0
        return result


class IncrementalSumWAT(WAT):
    """WAT with identical RNG/snapshots and O(D) simple aggregation.

    Parameters match WAT, except averaging must be simple. Both Standard and
    Exponential sampling and voting_zeroing are supported. Extra state: 16D
    bytes for float64 sum and int64 zero counts, even when VZ is disabled.
    """

    def __init__(self, base_learner, K=64, weighting="standard",
                 averaging="simple", voting_zeroing=False, seed=None):
        if averaging != "simple":
            raise ValueError("Running-sum ablation supports simple averaging only")
        super().__init__(base_learner, K, weighting, averaging, voting_zeroing, seed)
        self.reservoir = RunningSumReservoir(K, weighting, seed)
