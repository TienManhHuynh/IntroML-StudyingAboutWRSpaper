"""W1 tests: causal evaluation, drift boundaries and passive-state diagnostics."""
import unittest
import numpy as np
from experiments.run_drift_analysis import (
    AgeReservoir, build_models, evaluate, make_stream, recovery_samples, rolling_accuracy)
from src.wat.reservoir import WeightedReservoir

class TestDrift(unittest.TestCase):
    def test_deterministic_stream_and_drift_boundaries(self):
        X,y,m=make_stream(600,6,42,'abrupt')
        X2,y2,m2=make_stream(600,6,42,'abrupt')
        np.testing.assert_array_equal(X,X2)
        np.testing.assert_array_equal(y,y2)
        self.assertEqual(m,m2)
        X0,y0,_=make_stream(600,6,42,'none')
        np.testing.assert_array_equal(X,X0)
        np.testing.assert_array_equal(y[:300],y0[:300])
        np.testing.assert_array_equal(y[300:],-y0[300:])
        _,yg,mg=make_stream(600,6,42,'gradual')
        np.testing.assert_array_equal(yg[:300],y0[:300])
        np.testing.assert_array_equal(yg[mg['drift_end']:],-y0[mg['drift_end']:])

    def test_recovery_full_post_drift_window_and_sustain(self):
        self.assertEqual(recovery_samples(rolling_accuracy([1]*20,3),10,3,.8,2),4)
        self.assertIsNone(recovery_samples(rolling_accuracy([0]*20,3),10,3,.8,2))
        np.testing.assert_allclose(rolling_accuracy([1,0,1,1],2)[1:],[.5,.5,1])

    def test_predict_before_update(self):
        class Recorder:
            def __init__(self): self.seen=0
            def get_weights(self): return np.array([1 if self.seen else -1])
            def update(self,x,y): self.seen+=1
        models={'a':Recorder(),'b':Recorder()}
        summary,_=evaluate(models,np.ones((2,1)),np.ones(2),{
            'drift_start':1,'drift_end':1,'drift_present':True},window=1,every=1,sustain=1)
        self.assertEqual(summary[0]['pre_accuracy'],0)
        self.assertEqual(summary[0]['post_accuracy'],1)
        self.assertEqual(summary[0]['accuracy'],summary[1]['accuracy'])

    def test_monitor_does_not_change_sampling(self):
        for mode in ('standard','exponential'):
            a=WeightedReservoir(4,mode,42)
            b=AgeReservoir(4,mode,42)
            for i in range(30):
                b.before_offer=i
                self.assertEqual(a.offer(np.array([i,1.]),i%7),b.offer(np.array([i,1.]),i%7))
                np.testing.assert_array_equal(a.aggregate(),b.aggregate())
                self.assertEqual(len(b.births),len(b))
            births=np.array(list(b.births.values()))
            d=b.diagnostics(30,15)
            self.assertEqual(d['old_fraction'],np.mean(births<15))
            self.assertEqual(d['mean_age'],np.mean(30-births))

    def test_empty_reservoir_has_no_age_statistic(self):
        self.assertIsNone(AgeReservoir(2,'standard',42).diagnostics(1,1)['old_fraction'])

    def test_active_trajectory_is_not_ensemble_feedback(self):
        X,y,m=make_stream(100,4,42,'abrupt')
        for learner in ('pac','fsol'):
            models=build_models(4,learner,42,4,1,1,.5,.9)
            evaluate(models,X,y,m,window=10,every=5,sustain=5)
            for name in ('wat-standard','wat-exponential'):
                np.testing.assert_array_equal(models['base'].get_weights(),
                                              models[name].base_learner.get_weights())

    def test_initial_vector_birth_is_before_first_update(self):
        models=build_models(2,'pac',42,4,1,1,.5,.9)
        _,curves=evaluate(models,np.ones((2,2)),np.ones(2),{
            'drift_start':1,'drift_end':1,'drift_present':False},window=1,every=1,sustain=1)
        row=next(r for r in curves if r['method']=='wat-standard')
        self.assertEqual(row['old_fraction'],1)
        self.assertEqual(row['mean_age'],1)

if __name__=='__main__':
    unittest.main()
