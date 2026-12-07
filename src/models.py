"""Mô hình gợi ý: baseline phổ biến (numpy) và two-tower Retrieval (TFRS).

Tham khảo: https://github.com/tensorflow/recommenders
(docs/examples/basic_retrieval.ipynb, docs/examples/featurization.ipynb)
"""
import numpy as np

from src.config import TOP_KS


# --------------------------------------------------------------------------
# Baseline không dùng TensorFlow
# --------------------------------------------------------------------------
class RandomBaseline:
    """Điểm ngẫu nhiên: mốc sàn để kiểm tra độ đo (kỳ vọng top-K ≈ K / số phim)."""

    def __init__(self, seed=42):
        self.seed = seed

    def fit(self, train_df, items):
        self.n_items = len(items)
        return self

    def score_matrix(self, users, items):
        rng = np.random.RandomState(self.seed)
        return rng.rand(len(users), len(items))


class PopularityBaseline:
    """Gợi ý các phim có nhiều lượt đánh giá nhất trong tập train (như nhau cho mọi người).

    Điểm của phim = số lượt đánh giá trong tập train; hòa điểm được phá bằng thứ tự
    item_id tăng dần để thứ hạng là một thứ tự toàn phần, xác định.
    """

    def fit(self, train_df, items):
        counts = train_df["item_id"].value_counts()
        self.counts = counts.reindex(items["item_id"].values).fillna(0).values.astype("float64")
        # Trừ một lượng rất nhỏ theo vị trí để phá hòa (đều < 1 lượt).
        self.scores = self.counts - np.arange(len(self.counts)) * 1e-9
        return self

    def score_matrix(self, users, items):
        return np.tile(self.scores, (len(users), 1))


# --------------------------------------------------------------------------
# Two-tower với TensorFlow Recommenders
# --------------------------------------------------------------------------
def _pick(features, key):
    """Cho phép tháp nhận dict đặc trưng hoặc trực tiếp tensor ID (khi xuất SavedModel)."""
    return features[key] if isinstance(features, dict) else features


def build_towers(vocabs, embedding_dim=32, use_features=False, l2=0.0):
    """Tạo (user_model, item_model) là hai tf.keras.Model cho cùng không gian nhúng."""
    import tensorflow as tf
    reg = tf.keras.regularizers.l2(l2) if l2 > 0 else None

    class UserTower(tf.keras.Model):
        def __init__(self):
            super().__init__()
            self.id_lookup = tf.keras.layers.StringLookup(
                vocabulary=vocabs["user_id"], mask_token=None)
            # +1 cho token lạ (OOV) do StringLookup sinh ra.
            self.id_emb = tf.keras.layers.Embedding(len(vocabs["user_id"]) + 1, embedding_dim,
                                                    embeddings_regularizer=reg)
            self.use_features = use_features
            if use_features:
                small = max(embedding_dim // 4, 4)
                self.occ_lookup = tf.keras.layers.StringLookup(
                    vocabulary=vocabs["occupation"], mask_token=None)
                self.occ_emb = tf.keras.layers.Embedding(len(vocabs["occupation"]) + 1, small)
                self.gen_lookup = tf.keras.layers.StringLookup(
                    vocabulary=vocabs["gender"], mask_token=None)
                self.gen_emb = tf.keras.layers.Embedding(len(vocabs["gender"]) + 1, small)
                self.age_lookup = tf.keras.layers.StringLookup(
                    vocabulary=vocabs["age_bucket"], mask_token=None)
                self.age_emb = tf.keras.layers.Embedding(len(vocabs["age_bucket"]) + 1, small)
                self.proj = tf.keras.layers.Dense(embedding_dim)

        def call(self, features):
            x = self.id_emb(self.id_lookup(_pick(features, "user_id")))
            if not self.use_features:
                return x
            parts = [
                x,
                self.occ_emb(self.occ_lookup(features["occupation"])),
                self.gen_emb(self.gen_lookup(features["gender"])),
                self.age_emb(self.age_lookup(features["age_bucket"])),
            ]
            return self.proj(tf.concat(parts, axis=1))

    class ItemTower(tf.keras.Model):
        def __init__(self):
            super().__init__()
            self.id_lookup = tf.keras.layers.StringLookup(
                vocabulary=vocabs["item_id"], mask_token=None)
            self.id_emb = tf.keras.layers.Embedding(len(vocabs["item_id"]) + 1, embedding_dim,
                                                    embeddings_regularizer=reg)
            self.use_features = use_features
            if use_features:
                self.genre_dense = tf.keras.layers.Dense(max(embedding_dim // 2, 8), activation="relu")
                self.proj = tf.keras.layers.Dense(embedding_dim)

        def call(self, features):
            x = self.id_emb(self.id_lookup(_pick(features, "item_id")))
            if not self.use_features:
                return x
            g = self.genre_dense(features["genres"])
            return self.proj(tf.concat([x, g], axis=1))

    return UserTower(), ItemTower()


def item_sampling_probs(train_df, vocabs):
    """Xác suất một phim xuất hiện làm negative trong batch ≈ tần suất của nó trong tập train.

    Trả về mảng độ dài len(vocab)+1 theo đúng chỉ số của StringLookup (chỉ số 0 = OOV,
    gán xác suất nhỏ nhất)."""
    counts = train_df["item_id"].astype(str).value_counts()
    c = counts.reindex(vocabs["item_id"]).fillna(0).values.astype("float64")
    p = c / c.sum()
    floor = p[p > 0].min()
    p = np.where(p > 0, p, floor)
    return np.concatenate([[floor], p]).astype("float32")


def build_two_tower(vocabs, items_ds, embedding_dim=32, use_features=False, ks=TOP_KS,
                    item_probs=None, remove_accidental_hits=False, l2=0.0):
    """Mô hình two-tower: tfrs.tasks.Retrieval + tfrs.metrics.FactorizedTopK.

    `items_ds`: tf.data.Dataset (chưa batch) các phim ứng viên (dict item_id, genres).
    `item_probs`: nếu có (xem `item_sampling_probs`) thì hiệu chỉnh loss theo xác suất lấy mẫu
        (logQ correction) để bù thiên lệch do negative trong batch ưu tiên phim phổ biến.
    `remove_accidental_hits`: loại các negative trong batch trùng phim với positive.
    `l2`: hệ số điều chuẩn L2 cho các bảng embedding ID (0 = không dùng).
    """
    import tensorflow as tf
    import tensorflow_recommenders as tfrs

    user_model, item_model = build_towers(vocabs, embedding_dim, use_features, l2)
    probs = None if item_probs is None else tf.constant(item_probs)

    class TwoTowerModel(tfrs.Model):
        def __init__(self):
            super().__init__()
            self.user_model = user_model
            self.item_model = item_model
            # Task tính loss (có thể bật loại accidental hit); không gắn metric.
            self.loss_task = tfrs.tasks.Retrieval(
                remove_accidental_hits=remove_accidental_hits)
            # Task chỉ để cập nhật FactorizedTopK khi đánh giá.
            self.task = tfrs.tasks.Retrieval(
                metrics=tfrs.metrics.FactorizedTopK(
                    candidates=items_ds.batch(128).map(item_model),
                    ks=list(ks),
                )
            )

        def compute_loss(self, features, training=False):
            user_embeddings = self.user_model(features)
            positive_item_embeddings = self.item_model(features)
            kwargs = {}
            if probs is not None or remove_accidental_hits:
                idx = self.item_model.id_lookup(features["item_id"])
                if probs is not None:
                    kwargs["candidate_sampling_probability"] = tf.gather(probs, idx)
                if remove_accidental_hits:
                    kwargs["candidate_ids"] = idx
            # Loss: softmax với negative trong cùng batch (+ hiệu chỉnh nếu bật).
            loss = self.loss_task(user_embeddings, positive_item_embeddings,
                                  compute_metrics=False, **kwargs)
            if not training:
                # Chỉ tính FactorizedTopK khi đánh giá (nhanh hơn nhiều khi huấn luyện).
                self.task(user_embeddings, positive_item_embeddings, compute_metrics=True)
            return loss

    return TwoTowerModel()

def count_params(model):
    """Tổng số tham số huấn luyện được (model subclass chưa 'build' nên tự cộng)."""
    return int(sum(int(np.prod(v.shape)) for v in model.trainable_variables))
