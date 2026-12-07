"""Tiện ích: seed, lưu log JSON, vẽ biểu đồ."""
import json
import os
import random

import numpy as np

from src.config import FIGURE_DIR


def set_seed(seed=42):
    """Cố định seed cho random, numpy và TensorFlow (nếu đã cài)."""
    random.seed(seed)
    np.random.seed(seed)
    os.environ.setdefault("PYTHONHASHSEED", str(seed))
    try:
        import tensorflow as tf
        tf.keras.utils.set_random_seed(seed)
    except ImportError:
        pass


def save_json(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.grid": True,
                         "grid.alpha": 0.3, "figure.dpi": 100})
    return plt


def save_fig(fig, name):
    path = FIGURE_DIR / name
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    import matplotlib.pyplot as plt
    plt.close(fig)
    return path


def plot_history(history, name="two_tower_history.png", title="Quá trình huấn luyện two-tower"):
    """Loss (train/val trên hai trục tung chuẩn hóa thang đo) và FactorizedTopK trên validation."""
    plt = _plt()
    ep = np.arange(1, len(history["loss"]) + 1)
    fig, ax = plt.subplots(1, 2, figsize=(11.2, 4.2))
    ax0_r = ax[0].twinx()
    l1 = ax[0].plot(ep, history["loss"], color="#2B5B84", marker="o", ms=4, lw=1.7, label="Train loss")
    l2 = ax0_r.plot(ep, history["val_loss"], color="#DD8452", marker="s", ms=4, lw=1.7, ls="--", label="Val loss")
    l3 = ax[0].axvline(history["best_epoch"], color="#555555", ls=":", lw=1.4,
                       label=f"Epoch tối ưu = {history['best_epoch']}")
    ax[0].set(xlabel="Epoch", title="Diễn biến hàm mất mát (Train & Validation)")
    ax[0].set_ylabel("Train Loss (batch=2048)", color="#2B5B84")
    ax0_r.set_ylabel("Validation Loss (batch=4096)", color="#DD8452")
    ax0_r.grid(False)
    lines = l1 + l2 + [l3]
    ax[0].legend(lines, [l.get_label() for l in lines], loc="upper right", fontsize=8.5)

    for k, col in ((1, "#7F8C8D"), (10, "#2B5B84"), (50, "#2E8B57"), (100, "#C44E52")):
        key = f"val_factorized_top_k/top_{k}_categorical_accuracy"
        ax[1].plot(ep, history[key], marker="o", ms=3.5, lw=1.6, color=col, label=f"Top-{k}")
    ax[1].axvline(history["best_epoch"], color="#555555", ls=":", lw=1.4)
    ax[1].set(xlabel="Epoch", ylabel="Accuracy (validation)", title="FactorizedTopK trên tập Validation")
    ax[1].legend(loc="center right", fontsize=8.8)
    fig.suptitle(title, fontsize=11.5, fontweight="bold")
    return save_fig(fig, name)
