"""Khám phá dữ liệu (EDA) MovieLens 100K: thống kê và biểu đồ cho báo cáo."""
import numpy as np

from src.config import GENRES, LOG_DIR
from src.data import load_items, load_ratings, load_users
from src.utils import _plt, save_fig, save_json


def compute_stats(ratings, users, items):
    per_user = ratings.groupby("user_id").size()
    per_item = ratings.groupby("item_id").size()
    n_u, n_i, n = len(users), len(items), len(ratings)
    top20 = per_item.sort_values(ascending=False).head(int(0.2 * n_i)).sum() / n
    genre_counts = items[GENRES].sum().astype(int).to_dict()
    return {
        "n_ratings": int(n), "n_users": int(n_u), "n_items": int(n_i),
        "sparsity": float(1 - n / (n_u * n_i)),
        "density": float(n / (n_u * n_i)),
        "rating_mean": float(ratings["rating"].mean()),
        "rating_std": float(ratings["rating"].std()),
        "rating_counts": {int(k): int(v) for k, v in
                          ratings["rating"].value_counts().sort_index().items()},
        "per_user_min": int(per_user.min()), "per_user_max": int(per_user.max()),
        "per_user_mean": float(per_user.mean()), "per_user_median": float(per_user.median()),
        "per_item_min": int(per_item.min()), "per_item_max": int(per_item.max()),
        "per_item_mean": float(per_item.mean()), "per_item_median": float(per_item.median()),
        "items_with_lt5_ratings": int((per_item < 5).sum()),
        "items_with_1_rating": int((per_item == 1).sum()),
        "items_without_ratings": int(n_i - per_item.size),
        "top20pct_items_share_of_ratings": float(top20),
        "date_min": str(ratings["datetime"].min()), "date_max": str(ratings["datetime"].max()),
        "age_mean": float(users["age"].mean()), "age_min": int(users["age"].min()),
        "age_max": int(users["age"].max()),
        "gender_counts": users["gender"].value_counts().to_dict(),
        "occupation_counts": users["occupation"].value_counts().to_dict(),
        "genre_counts": genre_counts,
        "title_duplicates": int(items["title"].duplicated().sum()),
    }


def make_figures(ratings, users, items):
    plt = _plt()
    per_user = ratings.groupby("user_id").size()
    per_item = ratings.groupby("item_id").size().sort_values(ascending=False)
    paths = []

    # 1. Phân bố rating
    fig, ax = plt.subplots(figsize=(6, 4))
    rc = ratings["rating"].value_counts().sort_index()
    bars = ax.bar(rc.index.astype(str), rc.values, color="#4C72B0")
    for b, v in zip(bars, rc.values):
        ax.text(b.get_x() + b.get_width() / 2, v, f"{v:,}", ha="center", va="bottom", fontsize=9)
    ax.set(xlabel="Số sao", ylabel="Số lượt đánh giá", title="Phân bố điểm đánh giá")
    paths.append(save_fig(fig, "eda_rating_distribution.png"))

    # 2. Số đánh giá mỗi người dùng
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(per_user.values, bins=np.logspace(np.log10(per_user.min()),
                                              np.log10(per_user.max()), 30), color="#55A868")
    ax.set_xscale("log")
    ax.axvline(per_user.median(), color="red", ls="--", label=f"Trung vị = {per_user.median():.0f}")
    ax.set(xlabel="Số đánh giá của một người dùng (thang log)", ylabel="Số người dùng",
           title="Số lượt đánh giá trên mỗi người dùng")
    ax.legend()
    paths.append(save_fig(fig, "eda_ratings_per_user.png"))

    # 3. Đuôi dài theo phim
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(np.arange(1, len(per_item) + 1), per_item.values, color="#C44E52")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set(xlabel="Hạng của phim theo độ phổ biến (thang log)",
           ylabel="Số lượt đánh giá (thang log)", title="Phân bố đuôi dài của độ phổ biến phim")
    paths.append(save_fig(fig, "eda_item_popularity.png"))

    # 4. Thể loại
    fig, ax = plt.subplots(figsize=(8, 4.5))
    gc = items[GENRES].sum().sort_values()
    ax.barh(gc.index, gc.values, color="#8172B2")
    ax.set(xlabel="Số phim", title="Số phim theo thể loại (một phim có thể thuộc nhiều thể loại)")
    paths.append(save_fig(fig, "eda_genres.png"))

    # 5. Nhân khẩu học
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.2), gridspec_kw={"width_ratios": [1, 0.7, 1.5]})
    ax[0].hist(users["age"], bins=range(10, 76, 5), color="#4C72B0", edgecolor="white")
    ax[0].set(xlabel="Tuổi", ylabel="Số người dùng", title="Phân bố tuổi")
    g = users["gender"].value_counts()
    ax[1].bar(g.index, g.values, color=["#4C72B0", "#DD8452"])
    for x, v in zip(g.index, g.values):
        ax[1].text(x, v, str(v), ha="center", va="bottom")
    ax[1].set(xlabel="Giới tính", title="Giới tính")
    o = users["occupation"].value_counts().sort_values()
    ax[2].barh(o.index, o.values, color="#55A868")
    ax[2].set(xlabel="Số người dùng", title="Nghề nghiệp")
    paths.append(save_fig(fig, "eda_demographics.png"))

    # 6. Theo thời gian
    fig, ax = plt.subplots(figsize=(7, 4))
    m = ratings.set_index("datetime").resample("MS").size()
    ax.bar(m.index.strftime("%Y-%m"), m.values, color="#4C72B0")
    ax.tick_params(axis="x", rotation=45)
    ax.set(xlabel="Tháng", ylabel="Số lượt đánh giá", title="Số lượt đánh giá theo tháng")
    paths.append(save_fig(fig, "eda_ratings_over_time.png"))
    return paths


def run_eda():
    ratings, users, items = load_ratings(), load_users(), load_items()
    stats = compute_stats(ratings, users, items)
    save_json(stats, LOG_DIR / "eda_stats.json")
    paths = make_figures(ratings, users, items)
    return stats, paths


if __name__ == "__main__":
    s, p = run_eda()
    print(s)
    print(*p, sep="\n")
