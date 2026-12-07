"""Sinh bộ hình minh họa trực quan bổ sung cho Báo cáo 6 Chương chuẩn IT6094 - HaUI:
  1. fig_ch1_dataset_schema.png       : Lược đồ liên kết & mẫu bản ghi thật MovieLens 100K
  2. fig_ch2_mf_concept.png           : Minh họa Phân rã ma trận R ≈ P · Q^T và tích vô hướng
  3. fig_ch2_embedding_lookup.png     : Minh họa bằng số StringLookup (kèm OOV) -> Embedding
  4. fig_ch2_activations.png          : Đường cong hàm kích hoạt ReLU, Sigmoid và Tanh
  5. fig_ch2_inbatch_matrix.png       : Minh họa ma trận In-Batch Softmax B×B & Accidental Hits
  6. fig_ch3_data_pipeline.png        : Lưu đồ tiền xử lý, chia 72/8/20 và luồng tf.data.Dataset
  7. fig_ch4_system_flowchart.png     : Lưu đồ quy trình huấn luyện, kiểm định & xuất SavedModel
  8. fig_ch5_vanilla_vs_logq.png      : Đối sánh đường cong hội tụ TFRS gốc vs Two-Tower đề xuất
  9. fig_ch5_ablation_bars.png        : Biểu đồ kết quả nghiên cứu cắt bỏ (Ablation Study 5 bước)
 10. fig_ch5_demo_user42.png          : Trực quan hóa điểm tương đồng Top-10 gợi ý cho User #42
"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
import numpy as np

from src.config import FIGURE_DIR, LOG_DIR


def _save(fig, name):
    p = FIGURE_DIR / name
    fig.tight_layout()
    fig.savefig(p, dpi=220)
    plt.close(fig)
    return p


def _box(ax, x, y, w, h, text, fc="#EBF5FB", ec="#2874A6", fontsize=8.8, bold=False,
         color="#1A2530", radius=0.10, align="center"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.04,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=1.4,
    )
    ax.add_patch(patch)
    if text:
        tx = x + w / 2 if align == "center" else x + 0.14
        ax.text(tx, y + h / 2, text, ha=align, va="center",
                fontsize=fontsize, fontweight=("bold" if bold else "normal"),
                color=color, linespacing=1.28)


def _arrow(ax, x1, y1, x2, y2, label="", dy=0.18):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=6,head_width=3.4",
        color="#34495E", linewidth=1.5,
    )
    ax.add_patch(arr)
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, label, ha="center", va="center",
                fontsize=8.0, style="italic", color="#1B2631",
                bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.92))


def fig_dataset_schema():
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(11.5, 4.3))
    ax.set_xlim(0, 11.5); ax.set_ylim(0, 4.3); ax.axis("off")

    _box(ax, 0.25, 0.75, 3.3, 2.85, "", fc="#F4F9FD", ec="#2874A6", radius=0.12)
    _box(ax, 0.25, 3.0, 3.3, 0.6, "Bảng người dùng: u.user\n(943 bản ghi, phân tách '|')",
         fc="#D6EAF8", ec="#2874A6", bold=True, fontsize=8.8)
    ax.text(0.42, 1.85,
            "• user_id (PK) : 1 .. 943\n"
            "• age          : 7 .. 73 (TB: 34.1)\n"
            "• gender       : 'M' (670), 'F' (273)\n"
            "• occupation   : 21 nghề nghiệp\n"
            "• zip_code     : Mã bưu chính\n\n"
            "Mẫu: 42 | 30 | M | administrator",
            fontsize=8.1, va="center", family="DejaVu Sans", linespacing=1.32)

    _box(ax, 4.15, 0.95, 3.2, 2.55, "", fc="#FEFDF6", ec="#B7950B", radius=0.12)
    _box(ax, 4.15, 2.9, 3.2, 0.6, "Bảng tương tác: u.data\n(100.000 dòng, phân tách '\\t')",
         fc="#FCF3CF", ec="#B7950B", bold=True, fontsize=8.8)
    ax.text(4.32, 1.9,
            "• user_id (FK) : Mã người dùng\n"
            "• item_id (FK) : Mã bộ phim\n"
            "• rating       : Điểm 1 .. 5 sao\n"
            "• timestamp    : Giây Unix UTC\n\n"
            "Mẫu: 196  242  3  881250949",
            fontsize=8.1, va="center", linespacing=1.34)

    _box(ax, 7.95, 0.75, 3.3, 2.85, "", fc="#F4FBF7", ec="#1E8449", radius=0.12)
    _box(ax, 7.95, 3.0, 3.3, 0.6, "Bảng danh mục phim: u.item\n(1.682 bộ phim, mã hóa latin-1)",
         fc="#D4EFDF", ec="#1E8449", bold=True, fontsize=8.8)
    ax.text(8.12, 1.85,
            "• item_id (PK) : 1 .. 1.682\n"
            "• title        : Tên phim (Năm)\n"
            "• release_date : Ngày phát hành\n"
            "• genres[19]   : Vector nhị phân\n"
            "  0/1 cho 19 thể loại điện ảnh\n\n"
            "Mẫu: 50 | Star Wars (1977) | ...",
            fontsize=8.1, va="center", linespacing=1.32)

    _arrow(ax, 3.58, 2.2, 4.12, 2.2, "1 : N", dy=0.2)
    _arrow(ax, 7.92, 2.2, 7.38, 2.2, "1 : N", dy=0.2)
    ax.text(5.75, 0.28,
            "Mỗi người dùng có ≥ 20 đánh giá  |  Độ thưa ma trận 943 × 1.682 = 93,70%  |  0 cặp (user_id, item_id) trùng lặp",
            ha="center", fontsize=8.7, fontweight="bold", color="#1B4F72")
    return _save(fig, "fig_ch1_dataset_schema.png")


def fig_mf_concept():
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(11.2, 4.0))
    ax.set_xlim(0, 11.2); ax.set_ylim(0, 4.0); ax.axis("off")

    # Sparse matrix R
    ax.text(1.75, 3.55, "Ma trận tương tác thưa R\n(|U| × |I| = 943 × 1.682)", ha="center", fontsize=9, fontweight="bold")
    vals = [["5", "?", "3", "?", "?"],
            ["?", "4", "?", "?", "5"],
            ["4", "?", "?", "2", "?"],
            ["?", "?", "5", "4", "?"]]
    for r in range(4):
        for c in range(5):
            v = vals[r][c]
            fc = "#D6EAF8" if v != "?" else "#F8F9F9"
            rect = Rectangle((0.5 + c * 0.5, 2.6 - r * 0.5), 0.5, 0.5, facecolor=fc, edgecolor="#5D6D7E", lw=1)
            ax.add_patch(rect)
            ax.text(0.75 + c * 0.5, 2.85 - r * 0.5, v, ha="center", va="center",
                    fontsize=9, fontweight=("bold" if v != "?" else "normal"),
                    color=("#1B4F72" if v != "?" else "#99A3A4"))
    ax.text(1.75, 0.72, "93,70% ô chưa biết ('?')", ha="center", fontsize=8.3, style="italic", color="#7F8C8D")

    ax.text(3.48, 2.1, "≈", ha="center", va="center", fontsize=22, fontweight="bold", color="#2C3E50")

    # User latent P
    ax.text(4.8, 3.55, "Ma trận User P\n(943 × d)", ha="center", fontsize=9, fontweight="bold", color="#1A5276")
    p_vals = [["0.8", "0.2", "-0.5"],
              ["-0.3", "0.9", "0.4"],
              ["0.7", "0.1", "-0.6"],
              ["0.1", "0.8", "0.5"]]
    for r in range(4):
        for c in range(3):
            fc = "#AED6F1" if r == 0 else "#EBF5FB"
            rect = Rectangle((3.95 + c * 0.58, 2.6 - r * 0.5), 0.58, 0.5, facecolor=fc, edgecolor="#2874A6", lw=1)
            ax.add_patch(rect)
            ax.text(4.24 + c * 0.58, 2.85 - r * 0.5, p_vals[r][c], ha="center", va="center", fontsize=8.3)

    ax.text(6.05, 2.1, "×", ha="center", va="center", fontsize=18, fontweight="bold", color="#2C3E50")

    # Item latent Q^T
    ax.text(7.85, 3.55, "Ma trận Phim chuyển vị Q^T\n(d × 1.682)", ha="center", fontsize=9, fontweight="bold", color="#196F3D")
    q_vals = [["0.9", "-0.2", "0.6", "0.1", "-0.4"],
              ["0.3", "0.8", "0.2", "0.7", "0.9"],
              ["-0.4", "0.5", "-0.3", "0.6", "0.2"]]
    for r in range(3):
        for c in range(5):
            fc = "#A9DFBF" if c == 1 else "#E9F7EF"
            rect = Rectangle((6.45 + c * 0.56, 2.45 - r * 0.5), 0.56, 0.5, facecolor=fc, edgecolor="#1E8449", lw=1)
            ax.add_patch(rect)
            ax.text(6.73 + c * 0.56, 2.7 - r * 0.5, q_vals[r][c], ha="center", va="center", fontsize=8.2)

    _box(ax, 3.95, 0.3, 6.9, 0.78,
         "Ví dụ dự đoán ô trống (User 1, Phim 2):  s(u_1, i_2) = <p_1, q_2> = 0.8×(-0.2) + 0.2×0.8 + (-0.5)×0.5 = -0.25\n"
         "Các chiều ẩn d tự động mã hóa đặc trưng tiềm ẩn (hành động, hài hước, kinh điển, nhịp phim...)",
         fc="#FEF9E7", ec="#B7950B", fontsize=8.2)
    return _save(fig, "fig_ch2_mf_concept.png")


def fig_embedding_lookup():
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(11.2, 3.8))
    ax.set_xlim(0, 11.2); ax.set_ylim(0, 3.8); ax.axis("off")

    _box(ax, 0.25, 1.35, 2.0, 1.3,
         "Định danh thô\n(Chuỗi ký tự)\n\nuser_id = '42'\n(hoặc ID lạ '9999')",
         fc="#FDEDEC", ec="#B03A2E", fontsize=8.6, bold=True)
    _box(ax, 2.65, 0.85, 2.2, 2.3,
         "Tầng StringLookup\nvocab = ['1',..,'943']\n\n• '[OOV]' -> chỉ số 0\n• '1'     -> chỉ số 1\n  ...\n• '42'    -> k = 337\n  ...\n• '943'   -> chỉ số 943",
         fc="#EBF5FB", ec="#2874A6", fontsize=8.1)

    # Embedding table visualization
    ax.text(7.15, 3.42, "Ma trận trọng số Embedding E ∈ R^(944 × 32)", ha="center", fontsize=9, fontweight="bold", color="#1F618D")
    rows_lbl = ["k=0 (OOV)", "k=1 ('1')", "...", "k=337 ('42')", "...", "k=943 ('943')"]
    rows_val = ["[ 0.01, -0.02, ...,  0.00 ]",
                "[-0.14,  0.31, ...,  0.08 ]",
                "[  ... ,   ... , ...,   ...  ]",
                "[ 0.42, -0.19, ...,  0.65 ]",
                "[  ... ,   ... , ...,   ...  ]",
                "[ 0.11,  0.27, ..., -0.33 ]"]
    for idx, (rl, rv) in enumerate(zip(rows_lbl, rows_val)):
        y = 2.85 - idx * 0.42
        hi = idx == 3
        rect = Rectangle((6.0, y), 2.55, 0.38, facecolor=("#AED6F1" if hi else "#F8F9F9"),
                         edgecolor=("#1B4F72" if hi else "#BDC3C7"), lw=(1.6 if hi else 0.9))
        ax.add_patch(rect)
        ax.text(5.94, y + 0.19, rl, ha="right", va="center", fontsize=7.8,
                fontweight=("bold" if hi else "normal"), color="#2C3E50")
        ax.text(7.27, y + 0.19, rv, ha="center", va="center", fontsize=8.0,
                fontweight=("bold" if hi else "normal"), family="DejaVu Sans Mono")

    _box(ax, 9.0, 1.35, 1.98, 1.3,
         "Vector nhúng dày đặc\nu ∈ R^32\n\n[0.42, -0.19, ...,\n 0.65]\n(Khả vi hoàn toàn)",
         fc="#D4EFDF", ec="#1E8449", fontsize=8.4, bold=True)

    _arrow(ax, 2.28, 2.0, 2.62, 2.0, "Chuỗi")
    _arrow(ax, 4.88, 2.0, 5.25, 2.0, "")
    _arrow(ax, 8.58, 1.78, 8.97, 2.0, "Dòng k")
    return _save(fig, "fig_ch2_embedding_lookup.png")


def fig_activations():
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.grid": True, "grid.alpha": 0.3})
    x = np.linspace(-4, 4, 400)
    relu = np.maximum(0, x)
    sigmoid = 1.0 / (1.0 + np.exp(-x))
    tanh = np.tanh(x)

    fig, ax = plt.subplots(figsize=(8.4, 3.7))
    ax.plot(x, relu, lw=2.3, color="#2B5B84", label="ReLU: f(x) = max(0, x)  [Dùng ở tầng ẩn thể loại]")
    ax.plot(x, sigmoid, lw=2.0, ls="--", color="#DD8452", label="Sigmoid: σ(x) = 1 / (1 + e⁻ˣ)")
    ax.plot(x, tanh, lw=2.0, ls=":", color="#2E8B57", label="Tanh: f(x) = (eˣ - e⁻ˣ) / (eˣ + e⁻ˣ)")
    ax.axhline(0, color="#555555", lw=0.8)
    ax.axvline(0, color="#555555", lw=0.8)
    ax.set(xlabel="Giá trị đầu vào x", ylabel="Đầu ra f(x)",
           title="So sánh dạng đường cong của các hàm kích hoạt phi tuyến phổ biến",
           ylim=(-1.3, 4.1))
    ax.legend(loc="upper left", fontsize=8.8)
    return _save(fig, "fig_ch2_activations.png")


def fig_inbatch_matrix():
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(10.5, 4.3))
    ax.set_xlim(0, 10.5); ax.set_ylim(0, 4.3); ax.axis("off")

    ax.text(2.8, 3.92, "Ma trận điểm tương đồng trong lô S = U · V^T (kích thước B × B)",
            ha="center", fontsize=9.5, fontweight="bold", color="#1A2530")
    cols = ["v_1\n(Phim #50)", "v_2\n(Phim #181)", "v_3\n(Phim #100)", "v_4\n(Phim #50)"]
    rows = ["u_1 (xem #50)", "u_2 (xem #181)", "u_3 (xem #100)", "u_4 (xem #50)"]
    for j, cl in enumerate(cols):
        ax.text(1.9 + j * 1.05, 3.42, cl, ha="center", va="center", fontsize=8.0, fontweight="bold")
    for i, rl in enumerate(rows):
        ax.text(1.3, 2.85 - i * 0.62, rl, ha="right", va="center", fontsize=8.2, fontweight="bold")
        for j in range(4):
            is_pos = (i == j)
            is_acc = (not is_pos) and ((i == 0 and j == 3) or (i == 3 and j == 0))
            if is_pos:
                fc, ec, txt = "#D4EFDF", "#1E8449", "Cặp dương\ns^c_{m,m}"
            elif is_acc:
                fc, ec, txt = "#FADBD8", "#C0392B", "Accidental\nHit (-∞)"
            else:
                fc, ec, txt = "#EBF5FB", "#5499C7", "Mẫu âm\ns^c_{m,n}"
            rect = Rectangle((1.38 + j * 1.05, 2.55 - i * 0.62), 1.02, 0.58, facecolor=fc, edgecolor=ec, lw=1.3)
            ax.add_patch(rect)
            ax.text(1.89 + j * 1.05, 2.84 - i * 0.62, txt, ha="center", va="center", fontsize=7.5)

    _box(ax, 5.85, 0.72, 4.4, 2.85,
         "Giải thích cơ chế huấn luyện trên mỗi hàng m:\n\n"
         "1. Ô xanh lá (đường chéo chính m = n):\n"
         "   Cặp tương tác dương thật (u_m, v_m) -> cần\n"
         "   tối đa hóa xác suất Softmax.\n\n"
         "2. Ô xanh dương (ngoài đường chéo m ≠ n):\n"
         "   B - 1 mẫu âm tận dụng ngay trong lô, đã hiệu\n"
         "   chỉnh thiên lệch: s^c = <u_m, v_n> - log q(v_n).\n\n"
         "3. Ô đỏ nhạt (Accidental Hit: v_4 trùng Phim #50\n"
         "   với v_1): Bị loại khỏi mẫu số Softmax nhờ cờ\n"
         "   remove_accidental_hits=True để không phạt nhầm!",
         fc="#FEFDF8", ec="#7F8C8D", fontsize=8.0, align="left")
    return _save(fig, "fig_ch2_inbatch_matrix.png")


def fig_data_pipeline():
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(11.4, 3.3))
    ax.set_xlim(0, 11.4); ax.set_ylim(0, 3.3); ax.axis("off")

    _box(ax, 0.2, 0.95, 1.9, 1.45, "Tệp thô GroupLens\nu.data (100.000)\nu.user (943)\nu.item (1.682)",
         fc="#F4F6F8", ec="#5D6D7E", fontsize=8.3, bold=True)
    _box(ax, 2.5, 0.95, 2.05, 1.45, "Chuẩn hóa & Mã hóa\n• Ép chuỗi ID chuẩn\n• Rời rạc age_bucket\n• Multi-hot 19 genres",
         fc="#EBF5FB", ec="#2874A6", fontsize=8.2)
    _box(ax, 4.95, 0.95, 2.15, 1.45, "Chia tập cố định Seed\n• Train: 72.000 (72%)\n• Val  :  8.000  (8%)\n• Test : 20.000 (20%)",
         fc="#E8F8F5", ec="#117864", fontsize=8.2, bold=True)
    _box(ax, 7.5, 0.95, 1.85, 1.45, "Ước lượng trên Train\n• Từ điển StringLookup\n• Tần suất q(v) cho\n  hiệu chỉnh Log-Q",
         fc="#FEF9E7", ec="#B7950B", fontsize=8.1)
    _box(ax, 9.7, 0.95, 1.5, 1.45, "Luồng tf.data\n.cache()\n.shuffle()\n.batch(2048)\n.prefetch()",
         fc="#FDEDEC", ec="#B03A2E", fontsize=8.2, bold=True)

    _arrow(ax, 2.13, 1.68, 2.47, 1.68)
    _arrow(ax, 4.58, 1.68, 4.92, 1.68)
    _arrow(ax, 7.13, 1.68, 7.47, 1.68)
    _arrow(ax, 9.38, 1.68, 9.67, 1.68)
    ax.text(5.7, 0.32, "Đảm bảo 0% rò rỉ dữ liệu từ tập Validation/Test sang bước xây dựng từ điển và thống kê tần suất q(v)",
            ha="center", fontsize=8.5, style="italic", color="#1B4F72", fontweight="bold")
    return _save(fig, "fig_ch3_data_pipeline.png")


def fig_system_flowchart():
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(11.4, 3.5))
    ax.set_xlim(0, 11.4); ax.set_ylim(0, 3.5); ax.axis("off")

    _box(ax, 0.2, 1.15, 1.85, 1.35, "1. Khởi tạo\n• set_seed(seed)\n• Xây UserTower\n  & ItemTower",
         fc="#EBF5FB", ec="#2874A6", fontsize=8.3)
    _box(ax, 2.45, 1.15, 2.15, 1.35, "2. Pha Train (Epoch t)\n• Tính <u, v> - log q(v)\n• Loại Accidental Hits\n• Adam cập nhật θ",
         fc="#FEF9E7", ec="#B7950B", fontsize=8.2)
    _box(ax, 5.0, 1.15, 2.15, 1.35, "3. Pha Validation\n• Đo FactorizedTopK\n  trên 1.682 phim\n• Kiểm tra patience=5",
         fc="#E8F8F5", ec="#117864", fontsize=8.2)
    _box(ax, 7.55, 1.15, 1.8, 1.35, "4. Đánh giá Test\n• Khôi phục best θ*\n• FactorizedTopK\n• Filtered Metrics",
         fc="#F5EEF8", ec="#7D3C98", fontsize=8.2)
    _box(ax, 9.7, 1.15, 1.5, 1.35, "5. Phục vụ Demo\n• Xuất BruteForce\n  SavedModel\n• CLI & Notebook",
         fc="#D4EFDF", ec="#1E8449", fontsize=8.2, bold=True)

    _arrow(ax, 2.08, 1.82, 2.42, 1.82)
    _arrow(ax, 4.63, 1.82, 4.97, 1.82)
    _arrow(ax, 7.18, 1.82, 7.52, 1.82, "Dừng sớm")
    _arrow(ax, 9.38, 1.82, 9.67, 1.82)

    # Loop-back arrow when validation keeps improving
    arr = FancyArrowPatch((6.05, 2.53), (3.52, 2.53),
                          arrowstyle="-|>,head_length=6,head_width=3.3",
                          connectionstyle="arc3,rad=-0.28", color="#117864", lw=1.4)
    ax.add_patch(arr)
    ax.text(4.8, 3.08, "Chưa hết kiên nhẫn (tiếp tục Epoch t + 1)", ha="center", fontsize=8.0,
            color="#117864", style="italic")
    return _save(fig, "fig_ch4_system_flowchart.png")


def fig_vanilla_vs_logq():
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.grid": True, "grid.alpha": 0.3})
    res = json.loads((LOG_DIR / "results.json").read_text(encoding="utf-8"))
    hv = res["two_tower_vanilla"]["runs"][0]["history"]
    hp = res["two_tower_id"]["runs"][0]["history"]

    fig, ax = plt.subplots(1, 2, figsize=(11.0, 4.1))
    for a, k, ttl in ((ax[0], 10, "Validation FactorizedTopK Top-10"),
                      (ax[1], 100, "Validation FactorizedTopK Top-100")):
        key = f"val_factorized_top_k/top_{k}_categorical_accuracy"
        ep_v = np.arange(1, len(hv[key]) + 1)
        ep_p = np.arange(1, len(hp[key]) + 1)
        a.plot(ep_v, np.array(hv[key]) * 100, marker="s", lw=2.0, ls="--", color="#C44E52",
               label=f"Two-Tower gốc TFRS (đỉnh Epoch {hv['best_epoch']})")
        a.plot(ep_p, np.array(hp[key]) * 100, marker="o", lw=2.2, color="#2B5B84",
               label=f"Two-Tower đề xuất Adam+Log-Q (đỉnh Epoch {hp['best_epoch']})")
        a.set(xlabel="Epoch", ylabel="Độ chính xác trên tập Validation (%)", title=ttl)
        a.legend(loc="best", fontsize=8.5)
    fig.suptitle("Đối sánh trực tiếp quá trình hội tụ: TFRS gốc (suy thoái sau Epoch 1) và Mô hình đề xuất",
                 fontsize=11, fontweight="bold")
    return _save(fig, "fig_ch5_vanilla_vs_logq.png")


def fig_ablation_bars():
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.grid": True, "grid.alpha": 0.3})
    res = json.loads((LOG_DIR / "results.json").read_text(encoding="utf-8"))
    configs = [
        ("two_tower_vanilla", "(1) TFRS gốc: Adagrad(0.1), không Log-Q"),
        ("ablation_adam_nologq", "(2) Adam(0.002), bs=2048, không Log-Q"),
        ("ablation_adam_logq_only", "(3) Adam(0.002) + Hiệu chỉnh Log-Q"),
        ("two_tower_id", "(4) + Loại Accidental Hits + L2 (Đề xuất ID)"),
        ("two_tower_features", "(5) + Đặc trưng phụ User & 19 Thể loại"),
    ]
    labels = [c[1] for c in configs]
    t100 = [res[c[0]]["summary"]["test_top_100"]["mean"] * 100 for c in configs]
    ndcg10 = [res[c[0]]["summary"]["filtered_ndcg@10"]["mean"] * 100 for c in configs]

    y = np.arange(len(configs))
    fig, ax = plt.subplots(1, 2, figsize=(11.4, 4.0), sharey=True)
    colors = ["#C44E52", "#E07B53", "#5499C7", "#2B5B84", "#2E8B57"]

    b0 = ax[0].barh(y, t100, color=colors, height=0.58)
    for b, v in zip(b0, t100):
        ax[0].text(v + 0.5, b.get_y() + b.get_height() / 2, f"{v:.2f}%", va="center", fontsize=8.5, fontweight="bold")
    ax[0].set_xlim(0, 44)
    ax[0].set_yticks(y); ax[0].set_yticklabels(labels, fontsize=8.8)
    ax[0].invert_yaxis()
    ax[0].set(xlabel="Test FactorizedTopK Top-100 (%)", title="Tác động tới FactorizedTopK Top-100")

    b1 = ax[1].barh(y, ndcg10, color=colors, height=0.58)
    for b, v in zip(b1, ndcg10):
        ax[1].text(v + 0.5, b.get_y() + b.get_height() / 2, f"{v:.2f}%", va="center", fontsize=8.5, fontweight="bold")
    ax[1].set_xlim(0, 40)
    ax[1].set(xlabel="Filtered NDCG@10 (%)", title="Tác động tới chất lượng xếp hạng NDCG@10")
    return _save(fig, "fig_ch5_ablation_bars.png")


def fig_demo_user42():
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.grid": True, "grid.alpha": 0.3})
    res = json.loads((LOG_DIR / "results.json").read_text(encoding="utf-8"))
    q42 = res["qualitative"]["42"]
    recs = q42["two_tower"]
    titles = [f"#{i+1}. {r['title']}" for i, r in enumerate(recs)]
    scores = [r["score"] for r in recs]
    hits = [r["hit"] for r in recs]
    cols = ["#2E8B57" if h else "#4C72B0" for h in hits]

    fig, ax = plt.subplots(figsize=(9.6, 4.3))
    y = np.arange(len(recs))
    bars = ax.barh(y, scores, color=cols, height=0.62)
    for b, s, h in zip(bars, scores, hits):
        tag = "  [TRÚNG TẬP TEST]" if h else ""
        ax.text(s + 0.04, b.get_y() + b.get_height() / 2, f"{s:.3f}{tag}",
                va="center", fontsize=8.3, fontweight=("bold" if h else "normal"),
                color=("#1E6F3D" if h else "#1A2530"))
    ax.set_yticks(y); ax.set_yticklabels(titles, fontsize=8.7)
    ax.invert_yaxis()
    ax.set_xlim(0, max(scores) * 1.38)
    ax.set(xlabel="Điểm tương đồng tích vô hướng <u_42, v_i>",
           title=f"Minh họa Top-10 phim mới hệ thống gợi ý cho User #42 ({q42['gender']}, {q42['age']} tuổi, {q42['occupation']})")
    return _save(fig, "fig_ch5_demo_user42.png")


def make_extra_figures():
    return [
        fig_dataset_schema(),
        fig_mf_concept(),
        fig_embedding_lookup(),
        fig_activations(),
        fig_inbatch_matrix(),
        fig_data_pipeline(),
        fig_system_flowchart(),
        fig_vanilla_vs_logq(),
        fig_ablation_bars(),
        fig_demo_user42(),
    ]


if __name__ == "__main__":
    for p in make_extra_figures():
        print("Saved:", p)
