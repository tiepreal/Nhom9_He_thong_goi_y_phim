"""Sinh biểu đồ so sánh thực nghiệm, ablation study và phân tích không gian nhúng cho báo cáo."""
import numpy as np
import pandas as pd

from src import engine
from src.config import GENRES, LOG_DIR, TOP_KS
from src.models import PopularityBaseline
from src.utils import _plt, plot_history, save_fig, save_json

COLORS = {
    "random": "#9E9E9E",
    "popularity": "#DD8452",
    "two_tower_vanilla": "#C44E52",
    "two_tower_id": "#2B5B84",
    "two_tower_features": "#2E8B57",
}
LABELS = {
    "random": "Ngẫu nhiên",
    "popularity": "Phổ biến nhất (Popularity)",
    "two_tower_vanilla": "Two-Tower gốc (TFRS mặc định)",
    "two_tower_id": "Two-Tower đề xuất (ID + Log-Q)",
    "two_tower_features": "Two-Tower + Đặc trưng phụ",
}


def _get(results, name):
    if name in ("random", "popularity"):
        return results["baselines"][name]
    return results[name]["summary"]


def fig_comparison(results):
    plt = _plt()
    names = ["random", "popularity", "two_tower_vanilla", "two_tower_id", "two_tower_features"]
    fig, ax = plt.subplots(figsize=(10.2, 4.6))
    w = 0.16
    x = np.arange(len(TOP_KS))
    for j, n in enumerate(names):
        s = _get(results, n)
        m = [s[f"test_top_{k}"]["mean"] for k in TOP_KS]
        e = [s[f"test_top_{k}"]["std"] for k in TOP_KS]
        ax.bar(x + (j - 2.0) * w, m, w, yerr=e, capsize=2, label=LABELS[n], color=COLORS[n])
    ax.set_xticks(x)
    ax.set_xticklabels([f"Top-{k}" for k in TOP_KS])
    ax.set(ylabel="FactorizedTopK Accuracy (tập test)",
           title="So sánh FactorizedTopK giữa các mô hình (Trung bình ± SD qua 5 seed)")
    ax.legend(fontsize=8.8)
    return save_fig(fig, "fig_model_comparison.png")


def fig_filtered(results):
    plt = _plt()
    names = ["popularity", "two_tower_vanilla", "two_tower_id", "two_tower_features"]
    fig, ax = plt.subplots(1, 2, figsize=(11.2, 4.3))
    ks = (10, 50, 100)
    for a, metric, ttl in ((ax[0], "recall", "Recall@K"), (ax[1], "ndcg", "NDCG@K")):
        w = 0.2
        x = np.arange(len(ks))
        for j, n in enumerate(names):
            s = _get(results, n)
            m = [s[f"filtered_{metric}@{k}"]["mean"] for k in ks]
            e = [s[f"filtered_{metric}@{k}"]["std"] for k in ks]
            a.bar(x + (j - 1.5) * w, m, w, yerr=e, capsize=2, label=LABELS[n], color=COLORS[n])
        a.set_xticks(x)
        a.set_xticklabels([f"K = {k}" for k in ks])
        a.set(title=f"{ttl} (đã loại phim người dùng đã xem)", ylabel=ttl)
        a.legend(fontsize=8.2)
    return save_fig(fig, "fig_filtered_metrics.png")


def fig_dim_ablation(results):
    plt = _plt()
    dims = results["dims"]
    fig, ax = plt.subplots(1, 2, figsize=(11.0, 4.2))
    for k, c in ((10, "#2B5B84"), (50, "#2E8B57"), (100, "#C44E52")):
        m = [results["dim_ablation"][str(d)][f"test_top_{k}"]["mean"] for d in dims]
        e = [results["dim_ablation"][str(d)][f"test_top_{k}"]["std"] for d in dims]
        ax[0].errorbar(dims, m, yerr=e, marker="o", capsize=3, label=f"Top-{k}", color=c, lw=1.6)
    ax[0].set_xscale("log", base=2)
    ax[0].set_xticks(dims)
    ax[0].set_xticklabels(dims)
    ax[0].set(xlabel="Số chiều vector nhúng (d)", ylabel="FactorizedTopK Accuracy (test)",
              title="Ảnh hưởng của số chiều vector nhúng d")
    ax[0].legend()

    params = [results["dim_ablation"][str(d)]["n_params"] / 1000.0 for d in dims]
    r10 = [results["dim_ablation"][str(d)]["filtered_recall@10"]["mean"] for d in dims]
    ax2 = ax[1].twinx()
    l1 = ax[1].plot(dims, r10, marker="o", color="#2B5B84", lw=1.8, label="Filtered Recall@10")
    l2 = ax2.plot(dims, params, marker="s", ls="--", color="#8172B2", lw=1.6, label="Số tham số (nghìn)")
    ax[1].set_xscale("log", base=2)
    ax[1].set_xticks(dims)
    ax[1].set_xticklabels(dims)
    ax[1].set(xlabel="Số chiều vector nhúng (d)", ylabel="Filtered Recall@10",
              title="Đánh đổi Recall@10 và kích thước tham số")
    ax2.set_ylabel("Số lượng tham số (× 10³)")
    ax2.grid(False)
    lines = l1 + l2
    ax[1].legend(lines, [l.get_label() for l in lines], loc="upper left", fontsize=8.5)
    return save_fig(fig, "fig_dim_ablation.png")


def fig_bucket_and_coverage(results, cov_dict):
    """Biểu đồ phân tích hiệu ứng đuôi dài (Head/Mid/Tail Hit@50) và Độ phủ danh mục (Coverage@10)."""
    plt = _plt()
    fig, ax = plt.subplots(1, 2, figsize=(11.2, 4.3))
    names = ["popularity", "two_tower_vanilla", "two_tower_id", "two_tower_features"]
    buckets = [("head", "Head (Top 20%)"), ("mid", "Mid (30% giữa)"), ("tail", "Tail (50% hiếm)")]
    x = np.arange(len(buckets))
    w = 0.2
    for j, n in enumerate(names):
        s = _get(results, n)
        vals = [s[f"bucket_{b}_hit50"]["mean"] for b, _ in buckets]
        errs = [s[f"bucket_{b}_hit50"]["std"] for b, _ in buckets]
        ax[0].bar(x + (j - 1.5) * w, vals, w, yerr=errs, capsize=2, label=LABELS[n], color=COLORS[n])
    ax[0].set_xticks(x)
    ax[0].set_xticklabels([lbl for _, lbl in buckets])
    ax[0].set(ylabel="Tỉ lệ trúng Top-50 (đã lọc phim đã xem)",
              title="Khả năng truy xuất theo nhóm độ phổ biến phim")
    ax[0].legend(fontsize=8.0)

    c_names = ["popularity", "two_tower_vanilla", "two_tower_id", "two_tower_features"]
    c_vals = [cov_dict[n]["distinct_items"] for n in c_names]
    bars = ax[1].bar([LABELS[n].split(" (")[0] for n in c_names], c_vals,
                     color=[COLORS[n] for n in c_names])
    for b, v, n in zip(bars, c_vals, c_names):
        pct = cov_dict[n]["coverage"] * 100
        ax[1].text(b.get_x() + b.get_width() / 2, v + 8, f"{v} phim\n({pct:.1f}%)",
                   ha="center", va="bottom", fontsize=8.3)
    ax[1].set_ylim(0, max(c_vals) * 1.22)
    ax[1].tick_params(axis="x", rotation=14)
    ax[1].set(ylabel="Số phim khác nhau được gợi ý ở Top-10",
              title="Độ phủ danh mục (Catalog Coverage@10 trên 1.682 phim)")
    return save_fig(fig, "fig_longtail_coverage.png")


def item_embeddings(model, items):
    idict = {"item_id": items["item_id"].astype(str).values,
             "genres": items[GENRES].values.astype("float32")}
    return engine._embed(model.item_model, idict, 512)


def nearest_neighbors(emb, items, queries, k=5):
    norm = emb / np.maximum(np.linalg.norm(emb, axis=1, keepdims=True), 1e-12)
    out = {}
    for q in queries:
        idx = np.where(items["title"].values == q)[0]
        if len(idx) == 0:
            continue
        sims = norm @ norm[idx[0]]
        order = np.argsort(-sims)
        order = [o for o in order if o != idx[0]][:k]
        out[q] = [{"title": str(items["title"].values[o]), "cosine": float(sims[o])} for o in order]
    return out


def fig_tsne(emb, items, train, min_ratings=30, seed=42):
    from sklearn.manifold import TSNE
    plt = _plt()
    counts = train["item_id"].value_counts().reindex(items["item_id"].values).fillna(0).values
    keep = counts >= min_ratings
    sub = emb[keep]
    # Chuẩn hóa L2 để t-SNE phản ánh đúng lân cận góc Cosine trong không gian nhúng
    sub_norm = sub / np.maximum(np.linalg.norm(sub, axis=1, keepdims=True), 1e-12)
    xy = TSNE(n_components=2, perplexity=30, init="pca", random_state=seed).fit_transform(sub_norm)
    G = items[GENRES].values[keep]
    # Gán nhãn thể loại đặc trưng nhất (từ thể loại chuyên biệt đến phổ quát)
    priority = ["Children's", "Horror", "Sci-Fi", "Action", "Thriller", "Romance", "Comedy", "Drama"]
    palette = ["#17BECF", "#222222", "#2E8B57", "#C44E52", "#8172B2", "#E377C2", "#DD8452", "#4C72B0"]
    assigned = np.full(keep.sum(), "Khác", dtype=object)
    for g in reversed(priority):
        mask = G[:, GENRES.index(g)] == 1
        assigned[mask] = g

    fig, ax = plt.subplots(figsize=(8.8, 6.2))
    other = assigned == "Khác"
    if other.any():
        ax.scatter(xy[other, 0], xy[other, 1], s=14, c="#CCCCCC", label=f"Khác ({other.sum()})")
    for g, c in zip(priority, palette):
        mask = assigned == g
        ax.scatter(xy[mask, 0], xy[mask, 1], s=22, c=c, alpha=0.88, label=f"{g} ({mask.sum()})")
    ax.set(title=f"Phép chiếu t-SNE (Cosine) không gian nhúng phim ({keep.sum()} phim có ≥ {min_ratings} đánh giá)")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.legend(loc="best", fontsize=8.3, markerscale=1.2)
    return save_fig(fig, "fig_embedding_tsne.png"), int(keep.sum())


def coverage(scores_dict, splits, ctx, k=10):
    """Số phim khác nhau xuất hiện trong top-k của mọi người dùng (độ phủ danh mục)."""
    seen = pd.concat([splits["train"], splits["val"]], ignore_index=True)
    uidx = {u: i for i, u in enumerate(ctx.users["user_id"].values)}
    iidx = {m: i for i, m in enumerate(ctx.items["item_id"].values)}
    out = {}
    for name, sc in scores_dict.items():
        if sc is None:
            continue
        sc = sc.astype("float64").copy()
        sc[seen["user_id"].map(uidx).values, seen["item_id"].map(iidx).values] = -np.inf
        top = np.argsort(-sc, axis=1, kind="stable")[:, :k]
        n_dist = int(len(np.unique(top)))
        out[name] = {"distinct_items": n_dist, "coverage": float(n_dist / sc.shape[1])}
    return out


def make_all(results, ctx, extra):
    pop = PopularityBaseline().fit(extra["splits"]["train"], ctx.items)
    cov10 = coverage(
        {
            "popularity": pop.score_matrix(ctx.users, ctx.items),
            "two_tower_vanilla": extra.get("vanilla_scores"),
            "two_tower_id": extra["scores"],
            "two_tower_features": extra.get("feat_scores"),
        },
        extra["splits"], ctx, k=10,
    )
    paths = {
        "comparison": fig_comparison(results),
        "filtered": fig_filtered(results),
        "dim": fig_dim_ablation(results),
        "history": plot_history(
            results["two_tower_id"]["runs"][0]["history"],
            "fig_two_tower_history.png",
            title="Quá trình huấn luyện mô hình Two-Tower đề xuất (Adam + Log-Q)",
        ),
        "longtail": fig_bucket_and_coverage(results, cov10),
    }
    emb = item_embeddings(extra["model"], ctx.items)
    paths["tsne"], n_tsne = fig_tsne(emb, ctx.items, extra["splits"]["train"])
    queries = ["Star Wars (1977)", "Toy Story (1995)", "Fargo (1996)",
               "Pulp Fiction (1994)", "Titanic (1997)", "Scream (1996)"]
    extras = {
        "neighbors": nearest_neighbors(emb, ctx.items, queries),
        "tsne_n_items": n_tsne,
        "coverage_top10": cov10,
    }
    save_json(extras, LOG_DIR / "extras.json")
    return paths, extras
