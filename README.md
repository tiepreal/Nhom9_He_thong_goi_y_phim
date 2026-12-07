# Hệ thống gợi ý phim với TensorFlow Recommenders

Phát triển mô hình gợi ý phim bằng **vector nhúng (Embedding)** người dùng và phim trên thư viện **TensorFlow Recommenders (TFRS)**. Huấn luyện tác vụ truy xuất (**Retrieval**, kiến trúc mạng Hai tháp – *Two-Tower*) trên bộ dữ liệu **MovieLens 100K**, khắc phục thiên lệch lấy mẫu âm trong lô bằng **hiệu chỉnh Log-Q**, tích hợp đặc trưng phụ, đánh giá qua **FactorizedTopK** cùng bộ độ đo xếp hạng thực tế và xuất chỉ mục phục vụ thời gian thực **BruteForce SavedModel**.

**Học phần:** Trí tuệ nhân tạo (IT6094) – Trường CNTT&TT, Đại học Công nghiệp Hà Nội · **Nhóm 9**

| STT | Mã SV | Họ tên | Phụ trách chính |
|---|---|---|---|
| 1 | 2024603076 | Nguyễn Việt Tiệp | Kiến trúc dự án, pipeline dữ liệu MovieLens 100K & EDA |
| 2 | 2024604192 | Nguyễn Hoàng Nam | Mô hình cơ sở (Random, Popularity), độ đo NumPy & Unit Tests |
| 3 | 2024603783 | Nguyễn Duy Minh | Mô hình Two-Tower Retrieval (TFRS) & Hiệu chỉnh Log-Q |
| 4 | 2024603476 | Phan Hoài Nam | Mở rộng đặc trưng phụ (Side Features), Ablation Study & Chiều nhúng |
| 5 | 2024603109 | Nguyễn Ngọc Sáng | Chỉ mục BruteForce SavedModel, CLI/Notebooks Demo & t-SNE |

---

## Cấu trúc thư mục

```
Nhom9_He_thong_goi_y_phim/
├── main.py                                       # CLI: download | info | eda | train | recommend | experiments
├── requirements.txt                              # Danh sách gói thư viện Python
├── README.md                                     # Tổng quan đề tài, kết quả thực nghiệm & hướng dẫn chạy
├── DEFENSE_QA.md                                 # Tài liệu hỏi–đáp chuẩn bị bảo vệ vấn đáp
├── .gitignore                                    # Bỏ qua data/, outputs/, __pycache__/ khi đẩy lên GitHub
├── notebooks/
│   ├── 01_MovieLens_TFRS_Retrieval.ipynb         # Khung sườn: huấn luyện Two-Tower + BruteForce (chạy được trên Colab)
│   ├── 02_MovieLens_Experiments_Ablation.ipynb   # Tái lập thực nghiệm 5 seed, Ablation Study & biểu đồ báo cáo
│   └── 03_MovieLens_Demo.ipynb                   # Demo trực tiếp tra cứu người dùng & gợi ý phim cho buổi vấn đáp
├── src/
│   ├── config.py                                 # Đường dẫn, danh sách 19 thể loại, TOP_KS, siêu tham số mặc định
│   ├── data.py                                   # Tải, nạp MovieLens 100K, chia 72/8/20 và tạo luồng tf.data.Dataset
│   ├── models.py                                 # Random/Popularity Baseline, UserTower, ItemTower, TwoTowerModel
│   ├── engine.py                                 # Vòng lặp fit + EarlyStopping, FactorizedTopK, Filtered Metrics
│   ├── eda.py                                    # Thống kê mô tả eda_stats.json & 6 biểu đồ khám phá dữ liệu
│   ├── diagrams.py                               # Sinh tự động 4 sơ đồ kiến trúc & biểu đồ Use Case
│   ├── experiments.py                            # Thực nghiệm đa seed (5 seeds), Ablation, phân khúc đuôi dài & Latency
│   ├── report_figures.py                         # Biểu đồ so sánh, Coverage@10, lân cận Cosine & hình chiếu t-SNE
│   └── utils.py                                  # Cố định seed đa tầng, đọc/ghi JSON, tiện ích vẽ biểu đồ
├── tests/
│   └── test_pipeline.py                          # 10 bài kiểm thử đơn vị (unittest) kiểm chứng toàn bộ pipeline
├── data/                                         # Dữ liệu MovieLens 100K (gitignored, tự tải bằng `main.py download`)
├── outputs/
│   ├── checkpoints/                              # Trọng số mô hình & chỉ mục `two_tower_index/` (SavedModel)
│   ├── figures/                                  # 16 biểu đồ EDA, sơ đồ kiến trúc và biểu đồ thực nghiệm (.png)
│   └── logs/                                     # Kết quả định lượng (.json)
└── REPORT/
    ├── 9- Hệ thống gợi ý phim.docx               # Báo cáo Bài tập lớn hoàn chỉnh (41 trang, đúng quy định HaUI)
    └── build_report.py                           # Trình biên dịch tự động báo cáo Word từ kết quả thực nghiệm JSON
```

---

## Kết quả thực nghiệm chính (Trung bình ± Độ lệch chuẩn qua 5 seed độc lập)

Chia dữ liệu ngẫu nhiên có kiểm soát hạt giống `seed ∈ {42, 43, 44, 45, 46}` theo tỉ lệ **72% Train (72.000) / 8% Validation (8.000) / 20% Test (20.000)**:

| Mô hình | FactorizedTopK Top-10 | FactorizedTopK Top-50 | FactorizedTopK Top-100 | Filtered HitRate@10 | Filtered Recall@10 | Filtered NDCG@10 | Coverage@10 |
|---|---|---|---|---|---|---|---|
| Ngẫu nhiên (Random) | 0.58% ± 0.05% | 2.93% ± 0.09% | 5.91% ± 0.10% | 12.12% | 0.66% | 1.44% | — |
| Phổ biến nhất (Popularity) | 4.78% ± 0.18% | 17.50% ± 0.21% | 29.54% ± 0.18% | 76.34% | 11.46% | 21.67% | 2.62% (44 phim) |
| Two-Tower gốc (TFRS mặc định) | 3.28% ± 0.08% | 15.77% ± 0.27% | 27.05% ± 0.38% | 69.48% | 10.82% | 17.62% | 30.14% (507 phim) |
| **Two-Tower đề xuất (ID + Log-Q)** | **5.43% ± 0.13%** | 21.97% ± 1.07% | 36.23% ± 1.91% | **84.95%** | 17.56% | 32.70% | 8.50% (143 phim) |
| **Two-Tower + Đặc trưng phụ** | 5.23% ± 0.17% | **22.69% ± 0.80%** | **38.06% ± 1.50%** | **86.29%** | **18.23%** | **33.96%** | **18.31% (308 phim)** |

- **Độ trễ phục vụ trực tuyến (`BruteForce SavedModel`)**: ~**0.33 ms / truy vấn đơn**, ~**1.56 ms / toàn bộ lô 943 người dùng** trên CPU.

---

## Cách chạy

> Lưu ý: TensorFlow 2.15+ và `tensorflow-recommenders` tương thích chuẩn với **Python 3.9–3.12** (khuyến nghị Python 3.11) hoặc chạy trực tiếp trên **Google Colab**.

### Cách 1: Google Colab (nhanh, không cần cài môi trường máy cá nhân)
Tải `notebooks/01_MovieLens_TFRS_Retrieval.ipynb` lên [Google Colab](https://colab.research.google.com) và chọn **Runtime > Run all**.

### Cách 2: Chạy bằng CLI trên máy cục bộ
```bash
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python main.py download                              # tải MovieLens 100K vào data/ml-100k/
python main.py info                                  # in thống kê nhanh dữ liệu
python main.py eda                                   # xuất 6 biểu đồ EDA + 4 sơ đồ thiết kế
python -m unittest discover -s tests -v              # chạy 10 bài kiểm thử đơn vị
python main.py train --model two_tower               # huấn luyện Two-Tower đề xuất & lưu SavedModel
python main.py train --model two_tower --features    # huấn luyện Two-Tower + đặc trưng phụ
python main.py recommend --user 42 --k 10            # gợi ý Top-10 phim từ BruteForce SavedModel
python main.py experiments --seeds 5                 # tái lập toàn bộ thực nghiệm 5 seed & biểu đồ
python REPORT/build_report.py                        # xuất lại báo cáo Word chuẩn HaUI
```

### Cách 3: Chuẩn bị bảo vệ vấn đáp
- Mở `notebooks/03_MovieLens_Demo.ipynb` để demo trực tiếp gợi ý phim theo `user_id` bất kỳ.
- Xem [`DEFENSE_QA.md`](DEFENSE_QA.md) cho bộ câu hỏi và trả lời vấn đáp bám sát mã nguồn của nhóm.

---

## Tài liệu tham khảo

- Bộ dữ liệu MovieLens 100K: https://grouplens.org/datasets/movielens/100k/
- Thư viện TensorFlow Recommenders: https://github.com/tensorflow/recommenders
- Tài liệu chính thức TFRS: https://www.tensorflow.org/recommenders
