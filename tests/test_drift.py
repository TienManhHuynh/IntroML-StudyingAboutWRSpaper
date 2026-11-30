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



class TestRealDataAndBalancedMetrics(unittest.TestCase):
    def test_real_label_inversion_and_copy(self):
        from experiments.run_drift_analysis import label_drift
        y=np.tile([-1,1],100)
        baseline=y.copy()
        z,mask,m=label_drift(y,'abrupt',42)
        np.testing.assert_array_equal(y,baseline)
        np.testing.assert_array_equal(z[:100],y[:100])
        np.testing.assert_array_equal(z[100:],-y[100:])
        self.assertFalse(mask[:100].any())
        self.assertTrue(mask[100:].all())
        a=label_drift(y,'gradual',42)
        b=label_drift(y,'gradual',42)
        np.testing.assert_array_equal(a[0],b[0])
        np.testing.assert_array_equal(a[0][140:],-y[140:])

    def test_majority_only_does_not_get_high_balanced_score(self):
        from experiments.run_drift_analysis import balanced_score,rolling_balanced_accuracy
        y=np.array([-1]*99+[1])
        correct=(y==-1).astype(int)
        self.assertEqual(balanced_score(correct,y),.5)
        self.assertIsNone(balanced_score(correct[:99],y[:99]))
        v=rolling_balanced_accuracy(correct,y,100)
        self.assertTrue(np.isnan(v[:99]).all())
        self.assertEqual(v[-1],.5)
        self.assertIsNone(recovery_samples(rolling_balanced_accuracy(
            np.ones(200),np.ones(200),20),100,20,.8,10))

    def test_sparse_and_dense_results_match(self):
        from scipy import sparse
        X,y,m=make_stream(120,4,43,'abrupt')
        a=build_models(4,'pac',43,4,1,1,.5,.9)
        b=build_models(4,'pac',43,4,1,1,.5,.9)
        sa,ca=evaluate(a,X,y,m,window=10,every=10,sustain=5)
        sb,cb=evaluate(b,sparse.csr_matrix(X),y,m,window=10,every=10,sustain=5)
        self.assertEqual(sa,sb)
        self.assertEqual(ca,cb)

    def test_real_loader_excludes_vocabulary_partition(self):
        from unittest.mock import patch
        from scipy import sparse
        from src.data.loader import DatasetBundle
        from experiments.run_drift_analysis import prepare_real_stream
        X=sparse.csr_matrix(np.tile([3.,4.,0.],(200,1)))
        bundle=DatasetBundle(X[:50],X,np.tile([-1,1],25),np.tile([-1,1],100),
                             {'revision':'a'*40},np.arange(50),np.arange(1000,1200))
        with patch('src.data.loader.load_dataset',return_value=bundle) as loader:
            stream,y,indices,meta=prepare_real_stream('sst2',42,100,'sources.json')
        self.assertEqual(stream.shape,(100,3))
        self.assertTrue(sparse.issparse(stream))
        np.testing.assert_allclose(stream.toarray()[0],[.6,.8,0])
        np.testing.assert_array_equal(indices,np.arange(1000,1100))
        self.assertIn('outside stream',meta['preprocessing_w1'])
        self.assertEqual(loader.call_args.kwargs['seed'],42)
        with patch('src.data.loader.load_dataset',return_value=bundle):
            with self.assertRaises(ValueError):
                prepare_real_stream('sst2',42,300,'sources.json')

if __name__=='__main__':
    unittest.main()
