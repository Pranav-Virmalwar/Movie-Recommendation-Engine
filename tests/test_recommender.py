import unittest
from recommender import Recommender,evaluate,split_time

class TestRecommendation(unittest.TestCase):
    def setUp(self):
        self.rows=[(1,1,5,1),(1,2,5,2),(2,1,5,1),(2,3,5,2),(3,2,5,1),(3,3,4,2),(4,4,3,1)]
        self.model=Recommender(self.rows)
    def test_excludes_seen_and_cold_user_uses_popularity(self):
        self.assertFalse(set(self.model.recommend(1))&{1,2})
        self.assertEqual(self.model.recommend(999),self.model.recommend(999,baseline=True))
    def test_cold_item_counted_in_recall_denominator(self):
        m=evaluate(self.model,[(1,3,5,10),(1,99,5,10)],k=10)
        self.assertEqual(m['cold_item_targets'],1);self.assertEqual(m['total_targets'],2)
        self.assertLessEqual(m['recall_at_k'],.5)
    def test_global_timestamp_ties_never_cross_splits(self):
        rows=[(i,i,5,i//2) for i in range(100)]
        train,val,test,_=split_time(rows)
        self.assertLess(max(x[3] for x in train),min(x[3] for x in val))
        self.assertLess(max(x[3] for x in val),min(x[3] for x in test))
if __name__=='__main__':unittest.main()
