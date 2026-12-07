"""Sinh các sơ đồ kiến trúc lý thuyết và thiết kế phần mềm (Use Case, Kiến trúc lớp/mô-đun)
cho Báo cáo Bài tập lớn Học phần Trí tuệ nhân tạo (IT6094) - Nhóm 9."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

from src.config import FIGURE_DIR


def _setup_canvas(w=11, h=5.5):
    plt.rcParams.update({"font.family": "DejaVu Sans", "figure.dpi": 150})
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def _box(ax, x, y, w, h, text, fc="#EBF3FA", ec="#2B5B84", fontsize=9.5,
         bold=False, text_color="#1A2530", radius=0.12):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.04,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=1.5
    )
    ax.add_patch(patch)
    if text:
        weight = "bold" if bold else "normal"
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fontsize, fontweight=weight, color=text_color, linespacing=1.28)


def _arrow(ax, x1, y1, x2, y2, label="", color="#34495E", lw=1.5, rad=0.0,
           label_dx=0.0, label_dy=0.18):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=6,head_width=3.5",
        connectionstyle=f"arc3,rad={rad}",
        color=color, linewidth=lw
    )
    ax.add_patch(arr)
    if label:
        mx, my = (x1 + x2) / 2 + label_dx, (y1 + y2) / 2 + label_dy
        ax.text(
            mx, my, label, ha="center", va="center", fontsize=8.1,
            color="#1B2631", style="italic",
            bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.92),
        )


def draw_two_stage_pipeline():
    """Hình 1.1: Kiến trúc hai giai đoạn (Retrieval -> Ranking) của hệ gợi ý hiện đại."""
    fig, ax = _setup_canvas(11.6, 4.0)
    _box(ax, 0.25, 1.25, 1.95, 1.4,
         "Kho mục ứng viên\n(Corpus)\nN = 1.682 phim\n(hoặc hàng triệu mục)",
         fc="#F4F6F8", ec="#5D6D7E", bold=True, fontsize=8.9)
    _box(ax, 3.05, 1.05, 2.55, 1.8,
         "Giai đoạn 1: TRUY XUẤT\n(Retrieval - Trọng tâm BTL)\n\n• Mô hình Hai tháp (TFRS)\n• Tích vô hướng <u, v>\n• Chỉ mục BruteForce / ANN",
         fc="#D6EAF8", ec="#1F618D", fontsize=8.7)
    _box(ax, 6.45, 1.25, 2.15, 1.4,
         "Tập ứng viên thu gọn\nTop-M mục tiềm năng\n(M = 50 .. 100 phim)\nLoại phim đã xem",
         fc="#E8F8F5", ec="#117864", fontsize=8.7)
    _box(ax, 9.35, 1.15, 2.0, 1.6,
         "Giai đoạn 2: XẾP HẠNG\n& Phục vụ người dùng\n\n• Sắp xếp theo điểm số\n• Xuất danh sách Top-K\n(K = 5, 10 phim)",
         fc="#FEF9E7", ec="#B7950B", fontsize=8.7)

    _box(ax, 3.2, 3.18, 2.25, 0.58,
         "Truy vấn người dùng (u)\nID + Nhân khẩu học",
         fc="#FDEDEC", ec="#B03A2E", fontsize=8.5, bold=True)

    _arrow(ax, 2.24, 1.95, 3.01, 1.95, "Toàn bộ kho", label_dy=0.23)
    _arrow(ax, 4.32, 3.15, 4.32, 2.88)
    _arrow(ax, 5.64, 1.95, 6.41, 1.95, "Lọc nhanh", label_dy=0.23)
    _arrow(ax, 8.64, 1.95, 9.31, 1.95, "Top-K tối ưu", label_dy=0.23)

    ax.text(5.8, 0.35,
            "Đánh giá Giai đoạn Truy xuất bằng FactorizedTopK (Top-1/5/10/50/100) và HitRate / Recall / NDCG@K",
            ha="center", va="center", fontsize=9, color="#1F618D", fontweight="bold")
    p = FIGURE_DIR / "diag_two_stage_recsys.png"
    fig.tight_layout()
    fig.savefig(p, dpi=220)
    plt.close(fig)
    return p


def draw_two_tower_architecture():
    """Hình 1.2: Kiến trúc chi tiết mô hình Two-Tower Retrieval với hiệu chỉnh Log-Q trên TFRS."""
    fig, ax = _setup_canvas(11.8, 6.2)

    _box(ax, 0.3, 3.35, 5.15, 2.55, "", fc="#F7FBFF", ec="#5499C7", radius=0.18)
    ax.text(2.87, 5.7, "THÁP TRUY VẤN NGƯỜI DÙNG (USER TOWER)", ha="center",
            fontsize=9.5, fontweight="bold", color="#1A5276")

    _box(ax, 0.3, 0.4, 5.15, 2.55, "", fc="#F6FBF8", ec="#52BE80", radius=0.18)
    ax.text(2.87, 2.75, "THÁP ỨNG VIÊN PHIM (MOVIE / ITEM TOWER)", ha="center",
            fontsize=9.5, fontweight="bold", color="#196F3D")

    # User tower layers
    _box(ax, 0.5, 4.55, 1.45, 0.85, "Đầu vào User\nuser_id (chuỗi)\n[943 người dùng]",
         fc="#FFFFFF", ec="#2980B9", fontsize=8.3)
    _box(ax, 0.5, 3.55, 1.45, 0.82, "Đặc trưng phụ\ngender, age_bucket,\noccupation",
         fc="#FFFFFF", ec="#7FB3D5", fontsize=8.0)
    _box(ax, 2.25, 4.55, 1.45, 0.85, "StringLookup\n+ Embedding\n(944 × d)",
         fc="#D6EAF8", ec="#1F618D", fontsize=8.3, bold=True)
    _box(ax, 2.25, 3.55, 1.45, 0.82, "StringLookup\n+ Embedding nhỏ\n(d/4 mỗi trường)",
         fc="#EBF5FB", ec="#5499C7", fontsize=8.0)
    _box(ax, 3.98, 4.0, 1.28, 1.15, "Concatenate\n& Dense(d)\n(tùy chọn)\nVector u ∈ R^d",
         fc="#AED6F1", ec="#1B4F72", fontsize=8.3, bold=True)

    _arrow(ax, 1.97, 4.97, 2.23, 4.97)
    _arrow(ax, 1.97, 3.96, 2.23, 3.96)
    _arrow(ax, 3.72, 4.97, 3.95, 4.72)
    _arrow(ax, 3.72, 3.96, 3.95, 4.35)

    # Item tower layers
    _box(ax, 0.5, 1.6, 1.45, 0.85, "Đầu vào Phim\nitem_id (chuỗi)\n[1.682 bộ phim]",
         fc="#FFFFFF", ec="#27AE60", fontsize=8.3)
    _box(ax, 0.5, 0.6, 1.45, 0.82, "Thể loại phim\ngenres ∈ {0,1}^19\n(19 thể loại)",
         fc="#FFFFFF", ec="#7DCEA0", fontsize=8.0)
    _box(ax, 2.25, 1.6, 1.45, 0.85, "StringLookup\n+ Embedding\n(1683 × d)",
         fc="#D4EFDF", ec="#1E8449", fontsize=8.3, bold=True)
    _box(ax, 2.25, 0.6, 1.45, 0.82, "Dense(d/2, ReLU)\nBiểu diễn\nđa thể loại",
         fc="#E9F7EF", ec="#52BE80", fontsize=8.0)
    _box(ax, 3.98, 1.05, 1.28, 1.15, "Concatenate\n& Dense(d)\n(tùy chọn)\nVector v ∈ R^d",
         fc="#A9DFBF", ec="#145A32", fontsize=8.3, bold=True)

    _arrow(ax, 1.97, 2.02, 2.23, 2.02)
    _arrow(ax, 1.97, 1.01, 2.23, 1.01)
    _arrow(ax, 3.72, 2.02, 3.95, 1.77)
    _arrow(ax, 3.72, 1.01, 3.95, 1.40)

    _box(ax, 6.1, 2.45, 2.35, 1.45,
         "Tương đồng Tích vô hướng\ns(u, v) = <u, v> = U · V^T\nMa trận điểm trong lô (B × B)",
         fc="#FCF3CF", ec="#B7950B", fontsize=8.6, bold=True)
    _arrow(ax, 5.29, 4.55, 6.07, 3.45, "u ∈ R^(B×d)", label_dx=0.1, label_dy=0.22)
    _arrow(ax, 5.29, 1.62, 6.07, 2.85, "v ∈ R^(B×d)", label_dx=0.1, label_dy=-0.22)

    _box(ax, 9.1, 3.75, 2.45, 1.95,
         "Huấn luyện: tfrs.tasks.Retrieval\n\n• Hiệu chỉnh Log-Q:\n  s'(u,v) = s(u,v) - log q(v)\n• Loại Accidental Hits\n• In-Batch Softmax Loss",
         fc="#FADBD8", ec="#943126", fontsize=8.3)

    _box(ax, 9.1, 0.65, 2.45, 2.5,
         "Đánh giá & Triển khai TFRS\n\n• Đánh giá toàn kho (1.682 phim):\n  FactorizedTopK (K=1..100)\n• Lọc phim đã xem:\n  Hit / Recall / NDCG@K\n• Phục vụ trực tuyến:\n  BruteForce Index (SavedModel)",
         fc="#E8DAEF", ec="#6C3483", fontsize=8.2)

    _arrow(ax, 8.48, 3.45, 9.07, 4.45, "Huấn luyện", label_dx=-0.12, label_dy=0.22)
    _arrow(ax, 8.48, 2.85, 9.07, 2.05, "Đánh giá /\nPhục vụ", label_dx=-0.12, label_dy=-0.28)

    p = FIGURE_DIR / "diag_two_tower_arch.png"
    fig.tight_layout()
    fig.savefig(p, dpi=220)
    plt.close(fig)
    return p


def _draw_stick_actor(ax, cx, cy, label):
    head = Circle((cx, cy + 0.42), 0.16, facecolor="#EBF5FB", edgecolor="#1B4F72", linewidth=1.6)
    ax.add_patch(head)
    ax.plot([cx, cx], [cy + 0.26, cy - 0.15], color="#1B4F72", lw=1.6)
    ax.plot([cx - 0.24, cx + 0.24], [cy + 0.12, cy + 0.12], color="#1B4F72", lw=1.6)
    ax.plot([cx, cx - 0.2], [cy - 0.15, cy - 0.45], color="#1B4F72", lw=1.6)
    ax.plot([cx, cx + 0.2], [cy - 0.15, cy - 0.45], color="#1B4F72", lw=1.6)
    ax.text(cx, cy - 0.68, label, ha="center", va="top", fontsize=9, fontweight="bold", color="#1B4F72")


def draw_use_case_diagram():
    """Hình 2.7: Biểu đồ Use Case tổng quát của hệ thống gợi ý phim."""
    fig, ax = _setup_canvas(11.0, 5.8)

    _box(ax, 2.5, 0.35, 6.0, 5.15, "", fc="#FBFCFC", ec="#2C3E50", radius=0.08)
    ax.text(5.5, 5.25, "Hệ thống gợi ý phim (MovieLens 100K - TFRS)",
            ha="center", va="center", fontsize=10.5, fontweight="bold", color="#1A2530")

    _draw_stick_actor(ax, 1.1, 3.0, "Kỹ sư AI /\nNgười vận hành")
    _draw_stick_actor(ax, 9.9, 2.2, "Người dùng\nxem phim")

    ucs = [
        (5.5, 4.55, "UC01: Tải và kiểm định dữ liệu MovieLens 100K"),
        (5.5, 3.78, "UC02: Phân tích khám phá dữ liệu & trực quan hóa (EDA)"),
        (5.5, 3.01, "UC03: Huấn luyện mô hình Baseline & Two-Tower TFRS"),
        (5.5, 2.24, "UC04: Đánh giá FactorizedTopK & độ đo lọc phim đã xem"),
        (5.5, 1.47, "UC05: Xuất chỉ mục truy xuất BruteForce SavedModel"),
        (5.5, 0.72, "UC06: Truy vấn gợi ý Top-K phim cá nhân hóa"),
    ]
    for cx, cy, text in ucs:
        _box(ax, cx - 2.35, cy - 0.27, 4.7, 0.52, text,
             fc="#EBF5FB", ec="#2874A6", fontsize=8.8, radius=0.25)

    for _, cy, _ in ucs[:5]:
        ax.plot([1.45, 3.12], [3.05, cy], color="#566573", lw=1.2)
    ax.plot([1.45, 3.12], [2.9, 0.72], color="#566573", lw=1.2, ls="--")
    ax.plot([9.55, 7.88], [2.2, 0.72], color="#1E8449", lw=1.5)
    ax.plot([9.55, 7.88], [2.25, 2.24], color="#1E8449", lw=1.2, ls="--")

    p = FIGURE_DIR / "diag_use_case.png"
    fig.tight_layout()
    fig.savefig(p, dpi=220)
    plt.close(fig)
    return p


def draw_software_architecture():
    """Hình 2.8: Biểu đồ kiến trúc mô-đun và lớp phần mềm của chương trình."""
    fig, ax = _setup_canvas(11.4, 5.6)

    _box(ax, 3.1, 4.5, 5.2, 0.85,
         "main.py (Giao diện CLI điều phối trung tâm)\ndownload  |  info  |  eda  |  train  |  recommend  |  experiments",
         fc="#D6EAF8", ec="#1B4F72", bold=True, fontsize=8.9)

    _box(ax, 0.35, 2.8, 2.35, 1.15,
         "src/config.py\n• Đường dẫn dự án\n• TOP_KS, GENRES\n• DEFAULT_HPARAMS",
         fc="#F4F6F8", ec="#5D6D7E", fontsize=8.3)
    _box(ax, 3.0, 2.8, 2.55, 1.15,
         "src/data.py\n• load_ratings/users/items\n• split_ratings (72/8/20)\n• make_dataset (tf.data)",
         fc="#E8F8F5", ec="#117864", fontsize=8.3)
    _box(ax, 5.85, 2.8, 2.6, 1.15,
         "src/models.py\n• Random & PopularityBaseline\n• UserTower, ItemTower\n• TwoTowerModel (TFRS)",
         fc="#FEF9E7", ec="#B7950B", fontsize=8.3)
    _box(ax, 8.75, 2.8, 2.3, 1.15,
         "src/engine.py\n• fit() + EarlyStopping\n• evaluate_factorized()\n• ranking_metrics_filtered()",
         fc="#FDEDEC", ec="#B03A2E", fontsize=8.2)

    _box(ax, 0.65, 0.8, 3.05, 1.25,
         "src/eda.py & src/diagrams.py\n• Thống kê mô tả eda_stats.json\n• 6 biểu đồ EDA + 4 sơ đồ thiết kế",
         fc="#F5EEF8", ec="#7D3C98", fontsize=8.3)
    _box(ax, 4.1, 0.8, 3.35, 1.25,
         "src/experiments.py & report_figures.py\n• Thực nghiệm đa seed (5 seeds)\n• Ablation (Log-Q, Side Features, Dim)\n• t-SNE, Lân cận Cosine, Coverage",
         fc="#EBF5FB", ec="#2471A3", fontsize=8.2)
    _box(ax, 7.85, 0.8, 2.95, 1.25,
         "tests/test_pipeline.py\n• Kiểm thử đơn vị (unittest)\n• Đối chiếu công thức tính tay\n• Kiểm chứng TFRS == NumPy",
         fc="#EAFAF1", ec="#1E8449", fontsize=8.2)

    for tx in (1.52, 4.27, 7.15, 9.9):
        _arrow(ax, 5.7, 4.48, tx, 3.98)
    _arrow(ax, 4.27, 2.78, 2.17, 2.08)
    _arrow(ax, 5.77, 2.78, 5.77, 2.08)
    _arrow(ax, 9.6, 2.78, 9.32, 2.08)

    p = FIGURE_DIR / "diag_module_class.png"
    fig.tight_layout()
    fig.savefig(p, dpi=220)
    plt.close(fig)
    return p


def make_diagrams():
    return [
        draw_two_stage_pipeline(),
        draw_two_tower_architecture(),
        draw_use_case_diagram(),
        draw_software_architecture(),
    ]


if __name__ == "__main__":
    for p in make_diagrams():
        print("Saved:", p)
