"""Khởi tạo gói src - tự động bật chế độ Keras 2 (tf_keras) cho TensorFlow >= 2.16 để tương thích 100% với TensorFlow Recommenders."""
import os

os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")
