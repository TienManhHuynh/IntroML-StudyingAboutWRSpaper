"""W2 invariants: identical sampling and equivalent simple aggregation."""
import numpy as np
import pytest
from src.models.pac import PAC
from src.wat.wat import WAT
from src.wat.incremental import IncrementalSumWAT, RunningSumReservoir
from src.wat.reservoir import WeightedReservoir
from experiments.run_scaling_analysis import benchmark


@pytest.mark.parametrize('weighting',['standard','exponential'])
@pytest.mark.parametrize('vz',[False,True])
@pytest.mark.parametrize('K',[1,4,16])
def test_sampling_and_ensemble_equivalence(weighting,vz,K):
    a=WeightedReservoir(K,weighting,42)
    b=RunningSumReservoir(K,weighting,42)
    rng=np.random.default_rng(8)
    for i in range(250):
        w=rng.integers(-2,3,size=9).astype(float)
        survival=i if weighting=='exponential' else i%9
        assert a.offer(w,survival)==b.offer(w,survival)
        np.testing.assert_allclose(a.aggregate('simple',vz), b.aggregate('simple',vz),atol=1e-12)
        assert [c.log_race for c in a.candidates]==[c.log_race for c in b.candidates]
        b.aggregate('simple',vz)[:] = 99
        assert len(b)<=K


def test_empty_zero_terminal_and_detachment():
    a=WAT(PAC(2,C_err=1),K=4,seed=42)
    b=IncrementalSumWAT(PAC(2,C_err=1),K=4,seed=42)
    np.testing.assert_array_equal(b.get_weights(),[0,0])
    for x,y in [([1,0],1),([10,0],1),([1,0],-1),([0,1],1)]:
        a.update(x,y); b.update(x,y)
        np.testing.assert_allclose(a.get_weights(),b.get_weights(),atol=1e-12)
    before=len(b.reservoir)
    b.get_weights()[:] = 99
    b.predict(np.eye(2))
    assert len(b.reservoir)==before
    with pytest.raises(ValueError):
        IncrementalSumWAT(PAC(2,C_err=1),averaging='weighted')
    with pytest.raises(ValueError):
        RunningSumReservoir(1).aggregate()


@pytest.mark.parametrize('method',['wat','incremental','ema'])
def test_measurement_schema(method):
    row=benchmark(dict(dataset='synthetic',D=40,K=4,method=method,seed=42,
                       predict_every=3,samples=30))
    assert row['P']==10
    assert row['resident_count']<=4
    assert row['resident_bytes']==row['resident_count']*40*8
    assert row['rss_peak_bytes']>=row['rss_baseline_bytes']
    for key in ['update_s','aggregate_s','dot_s','wall_s','traced_peak_bytes']:
        assert np.isfinite(row[key]) and row[key]>=0
