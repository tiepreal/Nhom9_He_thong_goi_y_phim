"""Tải, nạp, chia dữ liệu MovieLens 100K và tạo tf.data.Dataset cho TFRS."""
import urllib.request
import zipfile

import numpy as np
import pandas as pd

from src.config import DATA_DIR, GENRES, ML100K_DIR, ML100K_URL

# Ranh giới nhóm tuổi (giống cách chia nhóm tuổi của MovieLens 1M).
AGE_BINS = [18, 25, 35, 45, 50, 56]


# --------------------------------------------------------------------------
# Tải và nạp dữ liệu thô
# --------------------------------------------------------------------------
def download_data():
    """Tải ml-100k.zip từ GroupLens và giải nén vào data/ml-100k/."""
    if (ML100K_DIR / "u.data").exists():
        print("Dữ liệu đã có sẵn:", ML100K_DIR)
        return
    zip_path = DATA_DIR / "ml-100k.zip"
    print("Đang tải", ML100K_URL)
    urllib.request.urlretrieve(ML100K_URL, zip_path)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(DATA_DIR)  # zip chứa thư mục ml-100k/
    zip_path.unlink()
    print("Hoàn tất:", ML100K_DIR)


def load_ratings(name="u.data"):
    """user_id, item_id, rating, timestamp, datetime (100,000 dòng)."""
    df = pd.read_csv(ML100K_DIR / name, sep="\t",
                     names=["user_id", "item_id", "rating", "timestamp"])
    df["datetime"] = pd.to_datetime(df["timestamp"], unit="s")
    return df


def load_users():
    """user_id, age, gender, occupation, zip_code (943 người dùng)."""
    return pd.read_csv(ML100K_DIR / "u.user", sep="|",
                       names=["user_id", "age", "gender", "occupation", "zip_code"])


def load_items():
    """item_id, title, release_date, ... + 19 cột thể loại 0/1 (1682 phim)."""
    cols = ["item_id", "title", "release_date", "video_release_date", "imdb_url"] + GENRES
    return pd.read_csv(ML100K_DIR / "u.item", sep="|", names=cols, encoding="latin-1")


def load_all():
    """Ghép ratings + users + items thành một bảng."""
    return (load_ratings()
            .merge(load_users(), on="user_id")
            .merge(load_items(), on="item_id"))


# --------------------------------------------------------------------------
# Chia dữ liệu
# --------------------------------------------------------------------------
def split_ratings(ratings, test_ratio=0.2, val_ratio=0.1, seed=42):
    """Xáo trộn ngẫu nhiên (cố định seed) rồi chia train/val/test.

    - test = `test_ratio` tổng số tương tác (mặc định 20%, giống TFRS).
    - val  = `val_ratio` của phần còn lại (mặc định 10% của 80% = 8%).
    Trả về dict {"train", "val", "test"} các DataFrame, không giao nhau.
    """
    n = len(ratings)
    idx = np.random.RandomState(seed).permutation(n)
    n_test = int(round(n * test_ratio))
    test_idx = idx[:n_test]
    rest = idx[n_test:]
    n_val = int(round(len(rest) * val_ratio))
    val_idx = rest[:n_val]
    train_idx = rest[n_val:]
    take = lambda ids: ratings.iloc[ids].reset_index(drop=True)
    return {"train": take(train_idx), "val": take(val_idx), "test": take(test_idx)}


# --------------------------------------------------------------------------
# Đặc trưng và tf.data
# --------------------------------------------------------------------------
def age_bucket(age):
    """Ánh xạ tuổi -> chỉ số nhóm tuổi (0..len(AGE_BINS))."""
    return np.digitize(np.asarray(age), AGE_BINS)


def _user_feature_table(users):
    t = users.copy()
    t["age_bucket"] = age_bucket(t["age"]).astype(str)
    return t.set_index("user_id")[["occupation", "gender", "age_bucket"]]


def _arrays(df, users, items):
    """Chuyển DataFrame tương tác thành dict các mảng numpy cho tf.data."""
    ut = _user_feature_table(users).loc[df["user_id"].values]
    genre_mat = items.set_index("item_id")[GENRES].loc[df["item_id"].values].values
    return {
        "user_id": df["user_id"].astype(str).values,
        "item_id": df["item_id"].astype(str).values,
        "occupation": ut["occupation"].astype(str).values,
        "gender": ut["gender"].astype(str).values,
        "age_bucket": ut["age_bucket"].astype(str).values,
        "genres": genre_mat.astype("float32"),
    }


def make_dataset(df, users, items, batch_size, shuffle=False, seed=42):
    """tf.data.Dataset các batch đặc trưng cho tập tương tác `df`."""
    import tensorflow as tf
    ds = tf.data.Dataset.from_tensor_slices(_arrays(df, users, items)).cache()
    if shuffle:
        ds = ds.shuffle(len(df), seed=seed, reshuffle_each_iteration=True)
        return ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return ds.batch(batch_size).cache().prefetch(tf.data.AUTOTUNE)


def make_items_dataset(items):
    """tf.data.Dataset (chưa batch) gồm toàn bộ phim ứng viên."""
    import tensorflow as tf
    return tf.data.Dataset.from_tensor_slices({
        "item_id": items["item_id"].astype(str).values,
        "genres": items[GENRES].values.astype("float32"),
    })


def vocabularies(users, items):
    """Từ vựng cho các lớp StringLookup (đã sắp xếp, dạng chuỗi)."""
    return {
        "user_id": np.array(sorted(users["user_id"].astype(str).unique())),
        "item_id": np.array(sorted(items["item_id"].astype(str).unique())),
        "occupation": np.array(sorted(users["occupation"].astype(str).unique())),
        "gender": np.array(sorted(users["gender"].astype(str).unique())),
        "age_bucket": np.array(sorted(set(age_bucket(users["age"]).astype(str)))),
    }
