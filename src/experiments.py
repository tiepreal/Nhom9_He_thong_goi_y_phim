"""Chạy toàn bộ thực nghiệm của đề tài và ghi kết quả vào outputs/logs/results.json.

Các nhóm thực nghiệm (mỗi cấu hình lặp lại trên 5 seed độc lập 42..46):
  1. Baseline không học sâu: RandomBaseline, PopularityBaseline.
  2. Mô hình Two-Tower gốc theo hướng dẫn TFRS (Adagrad lr=0.1, bs=8192, không Log-Q).
  3. Ablation Study thành phần kỹ thuật:
       - Adam (bs=2048) chưa hiệu chỉnh Log-Q
       - Adam + Hiệu chỉnh thiên lệch lấy mẫu Log-Q
       - Adam + Log-Q + Loại Accidental Hits + Điều chuẩn L2 (Two-Tower đề xuất, chỉ ID)
       - Two-Tower đề xuất + Đặc trưng phụ (nhân khẩu học người dùng & 19 thể loại phim)
  4. Khảo sát số chiều vector nhúng d in {8, 16, 32, 64, 128}.
  5. Phân tích theo nhóm độ phổ biến phim (Head/Mid/Tail), độ phủ danh mục (Coverage),
     độ trễ truy xuất BruteForce SavedModel, lân cận Cosine và gợi ý định tính.
"""
import time

import numpy as np
import pandas as pd

from src import engine
from src.config import CHECKPOINT_DIR, DEFAULT_HPARAMS, LOG_DIR, TOP_KS
from src.data import (load_items, load_ratings, load_users, make_dataset,
                      make_items_dataset, split_ratings, vocabularies)
from src.models import (PopularityBaseline, RandomBaseline, build_two_tower,
                        count_params, item_sampling_probs)
from src.utils import save_json, set_seed

DEFAULT_SEEDS = (42, 43, 44, 45, 46)
DIMS = (8, 16, 32, 64, 128)


class Context:
    """Dữ liệu dùng chung cho mọi lần chạy thực nghiệm."""

    def __init__(self):
        self.ratings = load_ratings()
        self.users = load_users()
        self.items = load_items()
        self.vocabs = vocabularies(self.users, self.items)
        self.items_ds = make_items_dataset(self.items)

    def split(self, seed):
        return split_ratings(self.ratings, DEFAULT_HPARAMS["test_ratio"],
                             DEFAULT_HPARAMS["val_ratio"], seed)


def _concat(a, b):
    return pd.concat([a, b], ignore_index=True)


def _eval_scores(ctx, scores, splits):
    """Tính đồng thời độ đo không lọc (tương đương FactorizedTopK) và có lọc phim đã xem."""
    seen = _concat(splits["train"], splits["val"])
    return {
        "unfiltered": engine.topk_accuracy_unfiltered(
            scores, splits["test"], ctx.users, ctx.items),
        "filtered": engine.ranking_metrics_filtered(
            scores, seen, splits["test"], ctx.users, ctx.items),
    }


def popularity_bucket_recall(ctx, scores, splits, k=50):
    """Phân tích Top-K hit rate trên tập test chia theo 3 nhóm độ phổ biến phim trong tập train:
    Head (20% phim phổ biến nhất), Mid (30% tiếp theo), Tail (50% phim ít lượt đánh giá nhất)."""
    counts = splits["train"]["item_id"].value_counts().reindex(
        ctx.items["item_id"].values).fillna(0).values
    q50, q80 = np.quantile(counts, [0.50, 0.80])
    item_ids = ctx.items["item_id"].values
    bucket_of = {}
    for iid, c in zip(item_ids, counts):
        if c >= q80:
            bucket_of[iid] = "head"
        elif c >= q50:
            bucket_of[iid] = "mid"
        else:
            bucket_of[iid] = "tail"

    uidx = {u: i for i, u in enumerate(ctx.users["user_id"].values)}
    iidx = {m: i for i, m in enumerate(item_ids)}
    seen = _concat(splits["train"], splits["val"])
    sc = scores.astype("float64").copy()
    sc[seen["user_id"].map(uidx).values, seen["item_id"].map(iidx).values] = -np.inf

    top_k_sets = {}
    for u_id, u_row in uidx.items():
        top_idx = np.argsort(-sc[u_row], kind="stable")[:k]
        top_k_sets[u_id] = set(item_ids[top_idx])

    hits = {"head": [], "mid": [], "tail": []}
    for row in splits["test"].itertuples():
        b = bucket_of[row.item_id]
        hits[b].append(float(row.item_id in top_k_sets[row.user_id]))
    return {b: float(np.mean(v)) if v else 0.0 for b, v in hits.items()}


def run_baselines(ctx, seed):
    splits = ctx.split(seed)
    out = {}
    for name, model in (("random", RandomBaseline(seed)), ("popularity", PopularityBaseline())):
        t0 = time.time()
        model.fit(splits["train"], ctx.items)
        scores = model.score_matrix(ctx.users, ctx.items)
        elapsed = time.time() - t0
        ev = _eval_scores(ctx, scores, splits)
        ev["train_time_sec"] = elapsed
        ev["bucket_hit50"] = popularity_bucket_recall(ctx, scores, splits, k=50)
        out[name] = ev
    return out


def run_two_tower(ctx, seed, embedding_dim=None, use_features=False, epochs=None,
                  lr=None, optimizer=None, batch_size=None, logq=True,
                  remove_accidental_hits=True, l2=None, save_as=None, verbose=0):
    """Huấn luyện + đánh giá một cấu hình Two-Tower; trả về (res, model, scores, splits)."""
    hp = DEFAULT_HPARAMS
    embedding_dim = embedding_dim if embedding_dim is not None else hp["embedding_dim"]
    epochs = epochs if epochs is not None else hp["epochs"]
    lr = lr if lr is not None else hp["lr"]
    optimizer = optimizer if optimizer is not None else hp["optimizer"]
    batch_size = batch_size if batch_size is not None else hp["batch_size"]
    l2 = hp["l2"] if l2 is None else l2

    splits = ctx.split(seed)
    set_seed(seed)
    train_ds = make_dataset(splits["train"], ctx.users, ctx.items, batch_size, shuffle=True, seed=seed)
    val_ds = make_dataset(splits["val"], ctx.users, ctx.items, 4096)
    test_ds = make_dataset(splits["test"], ctx.users, ctx.items, 4096)

    probs = item_sampling_probs(splits["train"], ctx.vocabs) if logq else None
    model = build_two_tower(
        ctx.vocabs, ctx.items_ds, embedding_dim, use_features,
        item_probs=probs, remove_accidental_hits=remove_accidental_hits, l2=l2,
    )
    t0 = time.time()
    history = engine.fit(
        model, train_ds, val_ds, epochs=epochs, lr=lr,
        optimizer=optimizer, patience=hp["patience"], seed=seed, verbose=verbose,
    )
    train_time = time.time() - t0

    scores = engine.score_matrix_two_tower(model, ctx.users, ctx.items)
    res = {
        "seed": seed,
        "embedding_dim": embedding_dim,
        "use_features": use_features,
        "optimizer": optimizer,
        "lr": lr,
        "batch_size": batch_size,
        "logq": logq,
        "remove_accidental_hits": remove_accidental_hits,
        "l2": l2,
        "epochs_run": len(history["loss"]),
        "best_epoch": history["best_epoch"],
        "train_time_sec": train_time,
        "n_params": count_params(model),
        "val": engine.evaluate_factorized(model, val_ds),
        "test": engine.evaluate_factorized(model, test_ds),
        "numpy": _eval_scores(ctx, scores, splits),
        "bucket_hit50": popularity_bucket_recall(ctx, scores, splits, k=50),
        "history": history,
    }

    if save_as:
        model.save_weights(str(CHECKPOINT_DIR / f"{save_as}.weights.h5"))
        if not use_features:
            import tensorflow as tf
            index = engine.build_brute_force_index(model, ctx.items_ds, k=10)
            index(tf.constant(["42"]))
            tf.saved_model.save(index, str(CHECKPOINT_DIR / f"{save_as}_index"))
    return res, model, scores, splits


def aggregate(runs, getter):
    """Trung bình ± độ lệch chuẩn mẫu (ddof=1) qua các seed."""
    vals = np.array([getter(r) for r in runs], dtype=float)
    std = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
    return {"mean": float(vals.mean()), "std": std, "values": vals.tolist()}


def summarize(runs):
    """Tóm tắt thống kê các lần chạy mô hình Two-Tower."""
    s = {"n_runs": len(runs), "n_params": runs[0]["n_params"]}
    for k in TOP_KS:
        s[f"test_top_{k}"] = aggregate(runs, lambda r, k=k: r["test"][f"top_{k}"])
        s[f"val_top_{k}"] = aggregate(runs, lambda r, k=k: r["val"][f"top_{k}"])
    for k in (5, 10, 50, 100):
        for m in ("hit", "precision", "recall", "ndcg"):
            s[f"filtered_{m}@{k}"] = aggregate(
                runs, lambda r, m=m, k=k: r["numpy"]["filtered"][f"{m}@{k}"])
    for b in ("head", "mid", "tail"):
        s[f"bucket_{b}_hit50"] = aggregate(runs, lambda r, b=b: r["bucket_hit50"][b])
    s["best_epoch"] = aggregate(runs, lambda r: r["best_epoch"])
    s["epochs_run"] = aggregate(runs, lambda r: r["epochs_run"])
    s["train_time_sec"] = aggregate(runs, lambda r: r["train_time_sec"])
    return s


def summarize_baseline(rows):
    entry = {"n_runs": len(rows), "n_params": 0}
    for k in TOP_KS:
        entry[f"test_top_{k}"] = aggregate(rows, lambda r, k=k: r["unfiltered"][f"top_{k}"])
    for k in (5, 10, 50, 100):
        for m in ("hit", "precision", "recall", "ndcg"):
            entry[f"filtered_{m}@{k}"] = aggregate(
                rows, lambda r, m=m, k=k: r["filtered"][f"{m}@{k}"])
    for b in ("head", "mid", "tail"):
        entry[f"bucket_{b}_hit50"] = aggregate(rows, lambda r, b=b: r["bucket_hit50"][b])
    entry["train_time_sec"] = aggregate(rows, lambda r: r["train_time_sec"])
    return entry


def benchmark_serving_latency(n_queries=200):
    """Đo độ trễ suy luận trung bình (ms/truy vấn) của chỉ mục BruteForce SavedModel."""
    import tensorflow as tf
    path = CHECKPOINT_DIR / "two_tower_index"
    if not path.exists():
        return None
    loaded = tf.saved_model.load(str(path))
    _ = loaded(tf.constant(["42"]))  # warm-up
    t0 = time.perf_counter()
    for uid in range(1, n_queries + 1):
        _ = loaded(tf.constant([str((uid % 943) + 1)]))
    single_ms = (time.perf_counter() - t0) * 1000.0 / n_queries

    batch_ids = tf.constant([str(i) for i in range(1, 944)])
    _ = loaded(batch_ids)
    t1 = time.perf_counter()
    for _ in range(20):
        _ = loaded(batch_ids)
    batch943_ms = (time.perf_counter() - t1) * 1000.0 / 20.0
    return {"single_query_ms": float(single_ms), "batch_943_users_ms": float(batch943_ms)}


def qualitative(ctx, scores, splits, user_ids=(42, 196, 13), k=10):
    """Gợi ý mẫu: phim yêu thích trong tập train, gợi ý của Two-Tower vs Popularity."""
    pop = PopularityBaseline().fit(splits["train"], ctx.items)
    pop_scores = pop.score_matrix(ctx.users, ctx.items)
    seen = _concat(splits["train"], splits["val"])
    test = splits["test"]
    u_info = ctx.users.set_index("user_id")
    out = {}
    for u in user_ids:
        tr = splits["train"][splits["train"]["user_id"] == u].merge(
            ctx.items[["item_id", "title"]], on="item_id")
        fav = tr.sort_values(["rating", "timestamp"], ascending=[False, True]).head(5)
        recs = engine.recommend_from_scores(scores, u, ctx.users, ctx.items, seen, k)
        precs = engine.recommend_from_scores(pop_scores, u, ctx.users, ctx.items, seen, k)
        held = set(test.loc[test["user_id"] == u, "item_id"])
        row_u = u_info.loc[u]
        out[str(u)] = {
            "age": int(row_u["age"]),
            "gender": str(row_u["gender"]),
            "occupation": str(row_u["occupation"]),
            "n_train": int(len(tr)),
            "n_test": int(len(held)),
            "favorites": fav[["title", "rating"]].to_dict("records"),
            "two_tower": [
                dict(title=r.title, item_id=int(r.item_id),
                     score=float(r.score), hit=bool(r.item_id in held))
                for r in recs.itertuples()
            ],
            "popularity": [
                dict(title=r.title, item_id=int(r.item_id), hit=bool(r.item_id in held))
                for r in precs.itertuples()
            ],
        }
    return out


def run_all(seeds=DEFAULT_SEEDS, dims=DIMS, epochs=None, out_name="results.json"):
    ctx = Context()
    results = {"seeds": list(seeds), "dims": list(dims), "hparams": DEFAULT_HPARAMS}

    # 1. Baselines
    base = [run_baselines(ctx, s) for s in seeds]
    results["baselines"] = {
        name: summarize_baseline([b[name] for b in base])
        for name in ("random", "popularity")
    }
    print("[1/6] Baselines xong", flush=True)

    # 2. Vanilla TFRS Two-Tower (cấu hình gốc hướng dẫn TFRS: Adagrad 0.1, bs=8192, không Log-Q)
    vanilla_runs, vanilla_extra = [], {}
    for i, s in enumerate(seeds):
        r, _, sc, _ = run_two_tower(
            ctx, s, 32, False, epochs, lr=0.1, optimizer="adagrad",
            batch_size=8192, logq=False, remove_accidental_hits=False, l2=0.0)
        vanilla_runs.append(r)
        if i == 0:
            vanilla_extra = {"scores": sc}
    results["two_tower_vanilla"] = {"summary": summarize(vanilla_runs), "runs": vanilla_runs}
    print(f"[2/6] Vanilla TFRS xong: top10={results['two_tower_vanilla']['summary']['test_top_10']['mean']:.4f}, "
          f"top100={results['two_tower_vanilla']['summary']['test_top_100']['mean']:.4f}", flush=True)

    # 3. Ablation trung gian: Adam không Log-Q & Adam chỉ có Log-Q
    adam_nologq = [
        run_two_tower(ctx, s, 32, False, epochs, lr=0.002, optimizer="adam",
                      batch_size=2048, logq=False, remove_accidental_hits=False, l2=0.0)[0]
        for s in seeds
    ]
    adam_logq_only = [
        run_two_tower(ctx, s, 32, False, epochs, lr=0.002, optimizer="adam",
                      batch_size=2048, logq=True, remove_accidental_hits=False, l2=0.0)[0]
        for s in seeds
    ]
    results["ablation_adam_nologq"] = {"summary": summarize(adam_nologq)}
    results["ablation_adam_logq_only"] = {"summary": summarize(adam_logq_only)}
    print("[3/6] Ablation trung gian xong", flush=True)

    # 4. Mô hình chính đề xuất: Two-Tower ID + Log-Q + Accidental Hits + L2
    main_runs, extra = [], {}
    for i, s in enumerate(seeds):
        r, model, scores, splits = run_two_tower(
            ctx, s, DEFAULT_HPARAMS["embedding_dim"], False, epochs,
            save_as="two_tower" if i == 0 else None)
        main_runs.append(r)
        if i == 0:
            extra = {"model": model, "scores": scores, "splits": splits,
                     "vanilla_scores": vanilla_extra["scores"]}
    results["two_tower_id"] = {"summary": summarize(main_runs), "runs": main_runs}
    print(f"[4/6] Two-Tower đề xuất (ID) xong: top10={results['two_tower_id']['summary']['test_top_10']['mean']:.4f}, "
          f"top100={results['two_tower_id']['summary']['test_top_100']['mean']:.4f}", flush=True)

    # 5. Mô hình mở rộng đa đặc trưng: Two-Tower + Side Features + Log-Q
    feat_runs, feat_scores0 = [], None
    for i, s in enumerate(seeds):
        r, _, sc, _ = run_two_tower(ctx, s, DEFAULT_HPARAMS["embedding_dim"], True, epochs)
        feat_runs.append(r)
        if i == 0:
            feat_scores0 = sc
    extra["feat_scores"] = feat_scores0
    results["two_tower_features"] = {"summary": summarize(feat_runs), "runs": feat_runs}
    print(f"[5/6] Two-Tower + Đặc trưng xong: top10={results['two_tower_features']['summary']['test_top_10']['mean']:.4f}, "
          f"top100={results['two_tower_features']['summary']['test_top_100']['mean']:.4f}", flush=True)

    # 6. Khảo sát số chiều vector nhúng
    results["dim_ablation"] = {}
    for d in dims:
        if d == DEFAULT_HPARAMS["embedding_dim"]:
            runs = main_runs
        else:
            runs = [run_two_tower(ctx, s, d, False, epochs)[0] for s in seeds]
        results["dim_ablation"][str(d)] = summarize(runs)
        print(f"      dim={d:3d}: top10={results['dim_ablation'][str(d)]['test_top_10']['mean']:.4f}, "
              f"top100={results['dim_ablation'][str(d)]['test_top_100']['mean']:.4f}", flush=True)

    # 7. Đo độ trễ phục vụ & phân tích định tính
    results["serving_latency"] = benchmark_serving_latency()
    results["qualitative"] = qualitative(ctx, extra["scores"], extra["splits"])

    # Chỉ giữ history đầy đủ cho seed đầu tiên của các mô hình chính để JSON gọn nhẹ
    for key in ("two_tower_vanilla", "two_tower_id", "two_tower_features"):
        for r in results[key]["runs"][1:]:
            r.pop("history", None)

    save_json(results, LOG_DIR / out_name)
    print("[6/6] Đã lưu toàn bộ kết quả thực nghiệm vào", LOG_DIR / out_name, flush=True)
    return results, ctx, extra


if __name__ == "__main__":
    run_all()
