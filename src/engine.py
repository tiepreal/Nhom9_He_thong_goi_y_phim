"""Huấn luyện, đánh giá và gợi ý."""
import numpy as np

from src.config import TOP_KS


# --------------------------------------------------------------------------
# Huấn luyện
# --------------------------------------------------------------------------
def fit(model, train_ds, val_ds, epochs=25, lr=0.002, optimizer="adam", patience=5, seed=42, verbose=0):
    """Huấn luyện mô hình Two-Tower; dừng sớm theo top-10 accuracy trên validation.

    Hỗ trợ cả bộ tối ưu 'adam' và 'adagrad'. Trả về dict lịch sử theo epoch kèm
    'best_epoch' (đếm từ 1); trọng số tốt nhất trên validation được khôi phục vào `model`.
    """
    import tensorflow as tf
    monitor = "val_factorized_top_k/top_10_categorical_accuracy"
    if optimizer == "adagrad":
        opt = tf.keras.optimizers.Adagrad(learning_rate=lr)
    elif optimizer == "adam":
        opt = tf.keras.optimizers.Adam(learning_rate=lr)
    else:
        raise ValueError(f"Bộ tối ưu không hỗ trợ: {optimizer}")
    model.compile(optimizer=opt)
    early = tf.keras.callbacks.EarlyStopping(
        monitor=monitor, mode="max", patience=patience, restore_best_weights=True)
    hist = model.fit(train_ds, validation_data=val_ds, epochs=epochs,
                     callbacks=[early], verbose=verbose)
    history = {k: [float(x) for x in v] for k, v in hist.history.items()}
    history["best_epoch"] = int(np.argmax(history[monitor])) + 1
    return history


def evaluate_factorized(model, ds):
    """FactorizedTopK của TFRS: tỉ lệ cặp (người dùng, phim) mà phim thật nằm trong top-K
    của TOÀN BỘ phim ứng viên. Trả về dict {'top_1': .., 'top_5': .., ..., 'loss': ..}."""
    raw = model.evaluate(ds, return_dict=True, verbose=0)
    out = {}
    for k in TOP_KS:
        out[f"top_{k}"] = float(raw[f"factorized_top_k/top_{k}_categorical_accuracy"])
    out["loss"] = float(raw["loss"])
    return out


# --------------------------------------------------------------------------
# Ma trận điểm
# --------------------------------------------------------------------------
def score_matrix_two_tower(model, users, items, batch_size=512):
    """Ma trận điểm (n_users × n_items) = <user_emb, item_emb>; thứ tự hàng/cột theo
    `users['user_id']` và `items['item_id']`."""
    import tensorflow as tf
    ud = {
        "user_id": users["user_id"].astype(str).values,
        "occupation": users["occupation"].astype(str).values,
        "gender": users["gender"].astype(str).values,
    }
    from src.data import age_bucket
    ud["age_bucket"] = age_bucket(users["age"]).astype(str)
    from src.config import GENRES
    idict = {
        "item_id": items["item_id"].astype(str).values,
        "genres": items[GENRES].values.astype("float32"),
    }
    u_emb = _embed(model.user_model, ud, batch_size)
    i_emb = _embed(model.item_model, idict, batch_size)
    return u_emb @ i_emb.T


def _embed(tower, data, batch_size):
    import tensorflow as tf
    n = len(next(iter(data.values())))
    chunks = []
    for s in range(0, n, batch_size):
        batch = {k: tf.constant(v[s:s + batch_size]) for k, v in data.items()}
        chunks.append(tower(batch).numpy())
    return np.concatenate(chunks, axis=0)


# --------------------------------------------------------------------------
# Độ đo xếp hạng (numpy) — dùng chung cho baseline và mô hình
# --------------------------------------------------------------------------
def _index_maps(users, items):
    uidx = {u: i for i, u in enumerate(users["user_id"].values)}
    iidx = {m: i for i, m in enumerate(items["item_id"].values)}
    return uidx, iidx


def topk_accuracy_unfiltered(scores, test_df, users, items, ks=TOP_KS):
    """Cùng ngữ nghĩa với tfrs.metrics.FactorizedTopK: với mỗi cặp test (u, i), phim i
    'trúng' ở mức K nếu có ít hơn K phim ứng viên có điểm lớn hơn điểm của i.
    (Không loại phim người dùng đã xem ở tập train.)"""
    uidx, iidx = _index_maps(users, items)
    u = test_df["user_id"].map(uidx).values
    i = test_df["item_id"].map(iidx).values
    rows = scores[u]                                   # (n_test, n_items)
    pos = rows[np.arange(len(u)), i][:, None]
    rank = (rows > pos).sum(axis=1)                    # 0 = đứng đầu
    return {f"top_{k}": float((rank < k).mean()) for k in ks}


def ranking_metrics_filtered(scores, seen_df, test_df, users, items, ks=TOP_KS):
    """HitRate/Precision/Recall/NDCG@K theo từng người dùng, có LOẠI các phim đã xem
    (seen_df: tập train [+ val]) khỏi danh sách gợi ý — đúng với tình huống thực tế.
    Trung bình trên các người dùng có ít nhất một phim trong tập test."""
    uidx, iidx = _index_maps(users, items)
    scores = scores.astype("float64").copy()
    su = seen_df["user_id"].map(uidx).values
    si = seen_df["item_id"].map(iidx).values
    scores[su, si] = -np.inf

    test_u = test_df["user_id"].map(uidx).values
    test_i = test_df["item_id"].map(iidx).values
    rel = {}
    for a, b in zip(test_u, test_i):
        rel.setdefault(a, set()).add(b)

    kmax = max(ks)
    discounts = 1.0 / np.log2(np.arange(2, kmax + 2))
    res = {k: {"hit": [], "precision": [], "recall": [], "ndcg": []} for k in ks}
    for u, relevant in rel.items():
        top = np.argsort(-scores[u], kind="stable")[:kmax]
        is_hit = np.array([t in relevant for t in top], dtype=float)
        for k in ks:
            h = is_hit[:k].sum()
            res[k]["hit"].append(float(h > 0))
            res[k]["precision"].append(h / k)
            res[k]["recall"].append(h / len(relevant))
            dcg = (is_hit[:k] * discounts[:k]).sum()
            idcg = discounts[:min(k, len(relevant))].sum()
            res[k]["ndcg"].append(dcg / idcg)
    return {f"{m}@{k}": float(np.mean(v))
            for k, d in res.items() for m, v in d.items()}


# --------------------------------------------------------------------------
# Gợi ý
# --------------------------------------------------------------------------
def recommend_from_scores(scores, user_id, users, items, seen_df=None, k=10):
    """Top-k phim gợi ý cho một người dùng từ ma trận điểm (có thể loại phim đã xem)."""
    uidx, _ = _index_maps(users, items)
    s = scores[uidx[user_id]].astype("float64").copy()
    if seen_df is not None:
        seen = set(seen_df.loc[seen_df["user_id"] == user_id, "item_id"])
        mask = items["item_id"].isin(seen).values
        s[mask] = -np.inf
    top = np.argsort(-s, kind="stable")[:k]
    out = items.iloc[top][["item_id", "title"]].copy()
    out["score"] = s[top]
    return out.reset_index(drop=True)


def build_brute_force_index(model, items_ds, k=10):
    """Chỉ mục BruteForce của TFRS (truy xuất top-k) từ tháp người dùng; nhận ID người dùng
    dạng chuỗi và trả về (điểm, item_id). Chỉ dùng cho mô hình chỉ-ID."""
    import tensorflow as tf
    import tensorflow_recommenders as tfrs
    index = tfrs.layers.factorized_top_k.BruteForce(model.user_model, k=k)
    ids = items_ds.map(lambda x: x["item_id"]).batch(100)
    embs = items_ds.batch(100).map(model.item_model)
    index.index_from_dataset(tf.data.Dataset.zip((ids, embs)))
    return index
