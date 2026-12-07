from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
ML100K_DIR = DATA_DIR / "ml-100k"
OUTPUT_DIR = ROOT_DIR / "outputs"
CHECKPOINT_DIR = OUTPUT_DIR / "checkpoints"
FIGURE_DIR = OUTPUT_DIR / "figures"
LOG_DIR = OUTPUT_DIR / "logs"
REPORT_DIR = ROOT_DIR / "REPORT"

for d in (DATA_DIR, CHECKPOINT_DIR, FIGURE_DIR, LOG_DIR, REPORT_DIR):
    d.mkdir(parents=True, exist_ok=True)

ML100K_URL = "https://files.grouplens.org/datasets/movielens/ml-100k.zip"

SEED = 42

GENRES = ["unknown", "Action", "Adventure", "Animation", "Children's", "Comedy",
          "Crime", "Documentary", "Drama", "Fantasy", "Film-Noir", "Horror",
          "Musical", "Mystery", "Romance", "Sci-Fi", "Thriller", "War", "Western"]

# Các mức K dùng cho FactorizedTopK và các độ đo xếp hạng.
TOP_KS = (1, 5, 10, 50, 100)

# Siêu tham số mặc định cho mô hình Two-Tower Retrieval (đã tinh chỉnh trên tập validation).
DEFAULT_HPARAMS = {
    "embedding_dim": 32,
    "batch_size": 2048,
    "epochs": 25,
    "patience": 5,
    "optimizer": "adam",
    "lr": 0.002,
    "l2": 1e-6,
    "logq_correction": True,
    "remove_accidental_hits": True,
    "test_ratio": 0.2,       # 80/20 giống TFRS
    "val_ratio": 0.1,        # lấy 10% của tập train (8% tổng dữ liệu) làm validation
    "use_features": False,   # False: chỉ ID; True: thêm đặc trưng người dùng/phim
}
