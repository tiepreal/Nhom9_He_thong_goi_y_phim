"""Kiểm thử đơn vị: chia dữ liệu, độ đo xếp hạng (so với giá trị tính tay), baseline.

Chạy:  python -m unittest discover -s tests -v
(Các test dùng TensorFlow tự bỏ qua nếu chưa cài TensorFlow.)
"""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import engine  # noqa: E402
from src.data import (load_items, load_ratings, load_users, split_ratings,  # noqa: E402
                      vocabularies)
from src.models import PopularityBaseline, RandomBaseline  # noqa: E402


def toy():
    users = pd.DataFrame({"user_id": [1, 2]})
    items = pd.DataFrame({"item_id": [1, 2, 3, 4, 5], "title": list("ABCDE")})
    scores = np.array([[0.9, 0.8, 0.7, 0.6, 0.5],
                       [0.1, 0.2, 0.3, 0.4, 0.5]])
    seen = pd.DataFrame({"user_id": [1], "item_id": [1]})
    test = pd.DataFrame({"user_id": [1, 1, 2], "item_id": [3, 5, 5]})
    return users, items, scores, seen, test


class TestData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r, cls.u, cls.i = load_ratings(), load_users(), load_items()

    def test_sizes_match_dataset_description(self):
        self.assertEqual(len(self.r), 100_000)
        self.assertEqual(len(self.u), 943)
        self.assertEqual(len(self.i), 1682)
        self.assertEqual(self.r["rating"].min(), 1)
        self.assertEqual(self.r["rating"].max(), 5)
        self.assertGreaterEqual(self.r.groupby("user_id").size().min(), 20)

    def test_no_duplicate_user_item_pairs(self):
        self.assertFalse(self.r.duplicated(["user_id", "item_id"]).any())

    def test_split_is_disjoint_complete_and_deterministic(self):
        s = split_ratings(self.r, 0.2, 0.1, seed=42)
        self.assertEqual(len(s["test"]), 20_000)
        self.assertEqual(len(s["val"]), 8_000)
        self.assertEqual(len(s["train"]), 72_000)
        key = lambda d: set(zip(d["user_id"], d["item_id"]))
        self.assertEqual(len(key(s["train"]) | key(s["val"]) | key(s["test"])), 100_000)
        self.assertFalse(key(s["train"]) & key(s["test"]))
        self.assertFalse(key(s["val"]) & key(s["test"]))
        self.assertFalse(key(s["train"]) & key(s["val"]))
        s2 = split_ratings(self.r, 0.2, 0.1, seed=42)
        pd.testing.assert_frame_equal(s["test"], s2["test"])
        s3 = split_ratings(self.r, 0.2, 0.1, seed=43)
        self.assertFalse(s["test"].equals(s3["test"]))

    def test_vocabularies(self):
        v = vocabularies(self.u, self.i)
        self.assertEqual(len(v["user_id"]), 943)
        self.assertEqual(len(v["item_id"]), 1682)
        self.assertEqual(len(v["gender"]), 2)


class TestMetrics(unittest.TestCase):
    def test_unfiltered_topk_hand_computed(self):
        users, items, scores, seen, test = toy()
        r = engine.topk_accuracy_unfiltered(scores, test, users, items, ks=(1, 3, 5))
        self.assertAlmostEqual(r["top_1"], 1 / 3)
        self.assertAlmostEqual(r["top_3"], 2 / 3)
        self.assertAlmostEqual(r["top_5"], 1.0)

    def test_filtered_metrics_hand_computed(self):
        users, items, scores, seen, test = toy()
        r = engine.ranking_metrics_filtered(scores, seen, test, users, items, ks=(2,))
        self.assertAlmostEqual(r["hit@2"], 1.0)
        self.assertAlmostEqual(r["precision@2"], 0.5)
        self.assertAlmostEqual(r["recall@2"], 0.75)
        dcg = 1 / np.log2(3)
        expected_ndcg = (dcg / (1 + dcg) + 1.0) / 2
        self.assertAlmostEqual(r["ndcg@2"], expected_ndcg)

    def test_filtering_never_recommends_seen_items(self):
        users, items, scores, seen, test = toy()
        rec = engine.recommend_from_scores(scores, 1, users, items, seen, k=4)
        self.assertNotIn(1, rec["item_id"].tolist())
        self.assertEqual(rec["item_id"].tolist(), [2, 3, 4, 5])


class TestBaselines(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r, cls.u, cls.i = load_ratings(), load_users(), load_items()
        cls.s = split_ratings(cls.r, 0.2, 0.1, seed=42)

    def test_popularity_matches_manual_ranking(self):
        m = PopularityBaseline().fit(self.s["train"], self.i)
        sc = m.score_matrix(self.u, self.i)
        self.assertTrue((sc == sc[0]).all())  # như nhau cho mọi người dùng
        top = self.i["item_id"].values[np.argsort(-sc[0], kind="stable")[:10]]
        counts = self.s["train"]["item_id"].value_counts()
        manual = sorted(counts.items(), key=lambda t: (-t[1], t[0]))[:10]
        self.assertEqual(top.tolist(), [k for k, _ in manual])

    def test_random_baseline_close_to_k_over_n(self):
        m = RandomBaseline(0).fit(self.s["train"], self.i)
        sc = m.score_matrix(self.u, self.i)
        r = engine.topk_accuracy_unfiltered(sc, self.s["test"], self.u, self.i, ks=(100,))
        self.assertAlmostEqual(r["top_100"], 100 / 1682, delta=0.01)


class TestTwoTower(unittest.TestCase):
    def test_tiny_training_logq_and_numpy_matches_tfrs(self):
        try:
            import tensorflow as tf
            import tensorflow_recommenders  # noqa: F401
        except ImportError:
            self.skipTest("TensorFlow/TFRS chưa được cài")
        import tempfile
        from src.data import make_dataset, make_items_dataset
        from src.models import build_two_tower, count_params, item_sampling_probs
        from src.utils import set_seed
        r, u, i = load_ratings(), load_users(), load_items()
        s = split_ratings(r, 0.2, 0.1, seed=1)
        voc = vocabularies(u, i)
        probs = item_sampling_probs(s["train"], voc)
        self.assertEqual(len(probs), len(voc["item_id"]) + 1)
        self.assertTrue((probs > 0).all())

        set_seed(1)
        items_ds = make_items_dataset(i)
        model = build_two_tower(voc, items_ds, embedding_dim=8,
                                item_probs=probs, remove_accidental_hits=True, l2=1e-6)
        tr = make_dataset(s["train"], u, i, 4096, shuffle=True, seed=1)
        va = make_dataset(s["val"], u, i, 4096)
        te = make_dataset(s["test"], u, i, 4096)
        engine.fit(model, tr, va, epochs=2, lr=0.002, optimizer="adam", patience=2)
        self.assertEqual(count_params(model), (944 + 1683) * 8)

        tfrs_res = engine.evaluate_factorized(model, te)
        scores = engine.score_matrix_two_tower(model, u, i)
        np_res = engine.topk_accuracy_unfiltered(scores, s["test"], u, i)
        for k in (1, 5, 10, 50, 100):
            self.assertAlmostEqual(tfrs_res[f"top_{k}"], np_res[f"top_{k}"], delta=2e-3,
                                   msg=f"top_{k} lệch giữa TFRS và numpy")

        # Kiểm tra đóng gói và tải lại BruteForce SavedModel
        index = engine.build_brute_force_index(model, items_ds, k=5)
        sc1, id1 = index(tf.constant(["42"]))
        with tempfile.TemporaryDirectory() as tmp:
            tf.saved_model.save(index, tmp)
            loaded = tf.saved_model.load(tmp)
            sc2, id2 = loaded(tf.constant(["42"]))
        np.testing.assert_allclose(sc1.numpy(), sc2.numpy(), rtol=1e-5)
        self.assertEqual(id1.numpy().tolist(), id2.numpy().tolist())


if __name__ == "__main__":
    unittest.main()
