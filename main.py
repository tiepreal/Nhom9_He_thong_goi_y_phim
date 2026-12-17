"""Giao diện dòng lệnh (CLI) của hệ thống gợi ý phim - Nhóm 9 (IT6094 - HaUI).

Các lệnh sử dụng:
    python main.py download                                # tải MovieLens 100K
    python main.py info                                    # in thống kê nhanh
    python main.py eda                                     # chạy EDA + sinh sơ đồ thiết kế
    python main.py train --model two_tower                 # huấn luyện Two-Tower đề xuất
    python main.py train --model two_tower --features      # huấn luyện Two-Tower + đặc trưng phụ
    python main.py train --model two_tower_vanilla         # huấn luyện Two-Tower gốc của TFRS
    python main.py train --model popularity                # đánh giá baseline phổ biến
    python main.py recommend --user 42 --k 10              # truy vấn gợi ý từ BruteForce SavedModel
    python main.py experiments                             # chạy toàn bộ thực nghiệm 5 seed cho báo cáo
"""
import argparse
import os

os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")

from src.config import CHECKPOINT_DIR, DEFAULT_HPARAMS, FIGURE_DIR, LOG_DIR, SEED
from src.data import download_data, load_items, load_ratings, load_users


def parse_args():
    p = argparse.ArgumentParser(description="Hệ thống gợi ý phim - MovieLens 100K + TFRS")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("download", help="Tải bộ dữ liệu MovieLens 100K")
    sub.add_parser("info", help="In thống kê tổng quan của dữ liệu")
    sub.add_parser("eda", help="Phân tích khám phá dữ liệu (EDA) và sinh sơ đồ thiết kế")

    t = sub.add_parser("train", help="Huấn luyện và đánh giá một mô hình")
    t.add_argument("--model",
                   choices=["random", "popularity", "two_tower_vanilla", "two_tower"],
                   default="two_tower")
    t.add_argument("--epochs", type=int, default=DEFAULT_HPARAMS["epochs"])
    t.add_argument("--embedding-dim", type=int, default=DEFAULT_HPARAMS["embedding_dim"])
    t.add_argument("--lr", type=float, default=None)
    t.add_argument("--optimizer", choices=["adam", "adagrad"], default=None)
    t.add_argument("--batch-size", type=int, default=None)
    t.add_argument("--features", action="store_true", help="Tích hợp đặc trưng người dùng & thể loại phim")
    t.add_argument("--no-logq", action="store_true", help="Tắt hiệu chỉnh thiên lệch lấy mẫu Log-Q")
    t.add_argument("--seed", type=int, default=SEED)

    r = sub.add_parser("recommend", help="Gợi ý Top-K phim cho một người dùng từ BruteForce SavedModel")
    r.add_argument("--user", type=int, required=True, help="Mã người dùng (1..943)")
    r.add_argument("--k", type=int, default=10, help="Số lượng phim gợi ý (tối đa 10 từ chỉ mục)")

    e = sub.add_parser("experiments", help="Chạy toàn bộ thực nghiệm đa seed cho báo cáo")
    e.add_argument("--seeds", type=int, default=5, help="Số lượng seed (42, 43, ...)")
    e.add_argument("--epochs", type=int, default=None)
    return p.parse_args()


def cmd_train(args):
    from src.experiments import Context, run_baselines, run_two_tower
    from src.utils import plot_history, save_json
    ctx = Context()
    if args.model in ("random", "popularity"):
        res = run_baselines(ctx, args.seed)[args.model]
        print(f"Baseline '{args.model}' (seed={args.seed}) trên tập test:")
        print("  FactorizedTopK-tương đương:", {k: round(v, 4) for k, v in res["unfiltered"].items()})
        print("  Độ đo có loại phim đã xem :",
              {k: round(v, 4) for k, v in res["filtered"].items() if k.endswith("@10")})
        save_json(res, LOG_DIR / f"{args.model}_result.json")
        return

    if args.model == "two_tower_vanilla":
        res, *_ = run_two_tower(
            ctx, args.seed, args.embedding_dim, False, args.epochs,
            lr=args.lr or 0.1, optimizer=args.optimizer or "adagrad",
            batch_size=args.batch_size or 8192,
            logq=False, remove_accidental_hits=False, l2=0.0,
            save_as=None, verbose=2,
        )
        tag = "two_tower_vanilla"
    else:
        tag = "two_tower_features" if args.features else "two_tower"
        res, *_ = run_two_tower(
            ctx, args.seed, args.embedding_dim, args.features, args.epochs,
            lr=args.lr, optimizer=args.optimizer, batch_size=args.batch_size,
            logq=not args.no_logq,
            remove_accidental_hits=not args.no_logq,
            save_as="two_tower" if not args.features else "two_tower_features",
            verbose=2,
        )

    print(f"\nEpoch tốt nhất (theo validation): {res['best_epoch']} / {res['epochs_run']} "
          f"| Số tham số: {res['n_params']:,} | Thời gian: {res['train_time_sec']:.1f}s")
    print("Test - FactorizedTopK (TFRS):", {k: round(v, 4) for k, v in res["test"].items()})
    print("Test - Độ đo có loại phim đã xem @10:",
          {k: round(v, 4) for k, v in res["numpy"]["filtered"].items() if k.endswith("@10")})
    plot_history(res["history"], f"{tag}_history.png")
    save_json(res, LOG_DIR / f"{tag}_result.json")
    print(f"Đã lưu kết quả vào outputs/logs/{tag}_result.json và biểu đồ vào outputs/figures/{tag}_history.png")


def cmd_recommend(args):
    import tensorflow as tf
    path = CHECKPOINT_DIR / "two_tower_index"
    if not path.exists():
        raise SystemExit("Chưa có chỉ mục BruteForce SavedModel. Hãy chạy: python main.py train --model two_tower")
    loaded = tf.saved_model.load(str(path))
    items = load_items().set_index("item_id")
    users = load_users().set_index("user_id")
    ratings = load_ratings()

    if args.user in users.index:
        u = users.loc[args.user]
        fav = (ratings[ratings["user_id"] == args.user]
               .merge(items.reset_index()[["item_id", "title"]], on="item_id")
               .sort_values(["rating", "timestamp"], ascending=[False, True])
               .head(5))
        print(f"Thông tin người dùng #{args.user}: Giới tính={u['gender']}, Tuổi={u['age']}, "
              f"Nghề nghiệp={u['occupation']}")
        print("5 phim người dùng đánh giá cao nhất trong lịch sử:")
        for r in fav.itertuples():
            print(f"  * {r.title} ({r.rating} sao)")

    scores, ids = loaded(tf.constant([str(args.user)]))
    print(f"\nTop-{min(args.k, 10)} phim truy xuất từ chỉ mục BruteForce SavedModel:")
    for rank, (s, i) in enumerate(zip(scores[0].numpy()[:args.k], ids[0].numpy()[:args.k]), 1):
        iid = int(i.decode("utf-8") if isinstance(i, bytes) else i)
        print(f"  {rank:2d}. [{iid:4d}] {items.loc[iid, 'title']}  (điểm tương đồng: {s:.3f})")


def main():
    args = parse_args()
    if args.cmd == "download":
        download_data()
    elif args.cmd == "info":
        r, u, i = load_ratings(), load_users(), load_items()
        sparsity = 1.0 - len(r) / (len(u) * len(i))
        print(f"ratings: {r.shape}, users: {u.shape}, items: {i.shape}")
        print(f"rating TB: {r['rating'].mean():.3f} ± {r['rating'].std():.3f} | độ thưa: {sparsity:.2%}")
    elif args.cmd == "eda":
        from src.diagrams import make_diagrams
        from src.eda import run_eda
        _, paths = run_eda()
        dpaths = make_diagrams()
        print(f"Đã lưu {len(paths)} biểu đồ EDA, {len(dpaths)} sơ đồ thiết kế vào {FIGURE_DIR} "
              f"và thống kê vào {LOG_DIR / 'eda_stats.json'}")
    elif args.cmd == "train":
        cmd_train(args)
    elif args.cmd == "recommend":
        cmd_recommend(args)
    elif args.cmd == "experiments":
        from src.diagrams import make_diagrams
        from src.eda import run_eda
        from src.experiments import run_all
        from src.report_figures import make_all
        run_eda()
        make_diagrams()
        seeds = tuple(range(SEED, SEED + args.seeds))
        results, ctx, extra = run_all(seeds=seeds, epochs=args.epochs)
        make_all(results, ctx, extra)
        print("Hoàn tất toàn bộ thực nghiệm và biểu đồ. Xem outputs/logs/ và outputs/figures/.")


if __name__ == "__main__":
    main()
