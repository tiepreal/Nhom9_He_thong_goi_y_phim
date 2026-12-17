"""Phần 3 Báo cáo BTL Học phần Trí tuệ nhân tạo (IT6094 - HaUI):
- CHƯƠNG 5: THỰC NGHIỆM VÀ ĐÁNH GIÁ
- CHƯƠNG 6: KẾT LUẬN
- PHỤ LỤC (Phụ lục 1: Mã nguồn chính; Phụ lục 2: Bảng phân công công việc nhóm 5 tuần)
- TÀI LIỆU THAM KHẢO
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from REPORT.docx_helpers import (
    add_bullet,
    add_chapter,
    add_code_box,
    add_figure,
    add_h2,
    add_h3,
    add_omml_equation,
    add_para,
    add_styled_table,
    mdelim,
    mfrac,
    mnary,
    mr,
    msub,
    mt,
    set_run_font,
)


def _fmt_ms(d, scale=100.0, digits=2):
    if scale == 100.0:
        return f"{d['mean'] * 100:.{digits}f}% ± {d['std'] * 100:.{digits}f}%"
    return f"{d['mean']:.{digits}f} ± {d['std']:.{digits}f}"


def _fmt_m(d, scale=100.0, digits=2):
    if scale == 100.0:
        return f"{d['mean'] * 100:.{digits}f}%"
    return f"{d['mean']:.{digits}f}"


def build_chapter5_experiments(doc, fig_dir, results, extras):
    """CHƯƠNG 5: THỰC NGHIỆM VÀ ĐÁNH GIÁ."""
    add_chapter(doc, "CHƯƠNG 5: THỰC NGHIỆM VÀ ĐÁNH GIÁ", page_break=True)

    # ---------------- 5.1 ----------------
    add_h2(doc, "5.1. Thiết lập thí nghiệm và hệ thống độ đo đánh giá")
    add_para(
        doc,
        "Toàn bộ thực nghiệm của đề tài được thực thi tự động qua mô-đun src/experiments.py và lặp lại độc lập "
        "trên 5 hạt giống ngẫu nhiên seed ∈ {42, 43, 44, 45, 46}. Mỗi hạt giống điều khiển đồng thời cả phép "
        "hoán vị chia tập dữ liệu (72.000 Train / 8.000 Validation / 20.000 Test), thứ tự xáo trộn lô mỗi epoch "
        "và khởi tạo trọng số ban đầu của mạng nơ-ron. Cách thiết lập đa hạt giống này loại bỏ hoàn toàn yếu tố "
        "may rủi của một lần chia dữ liệu đơn lẻ và cho phép báo cáo đầy đủ Giá trị trung bình ± Độ lệch chuẩn "
        "mẫu (Mean ± SD). Cấu hình môi trường và siêu tham số thực nghiệm được tổng hợp tại Bảng 5.1."
    )

    hp = results["hparams"]
    add_styled_table(
        doc,
        headers=["Hạng mục cấu hình", "Thông số chi tiết", "Ghi chú kỹ thuật"],
        rows=[
            ["Ngôn ngữ & Framework", "Python 3.11 | TensorFlow 2.15.1 | TFRS 0.7.3", "Tương thích VS Code Local & Google Colab"],
            ["Thư viện khoa học dữ liệu", "NumPy 1.26, Pandas 3.0, Scikit-learn, Matplotlib", "Tính độ đo ma trận, giảm chiều t-SNE, vẽ biểu đồ"],
            ["Phân chia dữ liệu (5 seeds)", "Train: 72.000 | Val: 8.000 | Test: 20.000", "Seeds = {42, 43, 44, 45, 46}, không giao nhau"],
            ["Two-Tower gốc (TFRS mặc định)", "Adagrad (lr = 0,1), batch_size = 8.192, d = 32", "Theo sát hướng dẫn basic_retrieval của TFRS"],
            ["Two-Tower đề xuất (ID & Features)", f"Adam (lr = {hp['lr']}), batch_size = {hp['batch_size']}, d = {hp['embedding_dim']}", "Bật Log-Q + Loại Accidental Hits + L2 = 1e-6"],
            ["Chính sách dừng sớm", f"Tối đa {hp['epochs']} epochs, EarlyStopping (patience = {hp['patience']})", "Theo dõi val Top-10, tự khôi phục best weights"],
        ],
        caption_text="Bảng 5.1: Thiết lập môi trường phần mềm và cấu hình siêu tham số cho các nhóm thực nghiệm",
        col_widths_cm=[4.2, 5.5, 5.8],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=10.3,
    )

    add_para(
        doc,
        "Để đánh giá toàn diện chất lượng truy xuất từ góc độ chuẩn thư viện TFRS lẫn trải nghiệm thực tế của "
        "người dùng cuối, nhóm sử dụng hệ thống 6 độ đo toán học chính xác dưới đây:"
    )
    add_para(
        doc,
        "1. Độ đo chuẩn FactorizedTopK@K (tfrs.metrics.FactorizedTopK): Đo tỉ lệ các cặp kiểm thử (u, i*) ∈ D_test "
        "mà bộ phim thật i* có ít hơn K bộ phim khác trong toàn bộ kho I (|I| = 1.682 phim, chưa lọc phim đã "
        "xem ở tập Train) đạt điểm tương đồng cao hơn nó:"
    )
    add_omml_equation(
        doc,
        mt("FactorizedTopK@") + mr("K") + mt(" = ")
        + mfrac(mt("1"), mdelim(msub(mr("D"), mt("test")), "|", "|"))
        + mnary("∑", mdelim(mr("u") + mt(", ") + mr("i*")) + mt("∈") + msub(mr("D"), mt("test")), "",
                mt("𝕀") + mdelim(
                    mdelim(mr("j") + mt(" ∈ ") + mr("I") + mt(" : ") + mr("s") + mdelim(mr("u") + mt(",") + mr("j"))
                           + mt(" > ") + mr("s") + mdelim(mr("u") + mt(",") + mr("i*")), "|{", "}|")
                    + mt(" < ") + mr("K")
                )),
        "5.1",
    )
    add_para(
        doc,
        "2. Bộ độ đo thực tế có lọc phim đã xem (Filtered Ranking Metrics): Với mỗi người dùng u ∈ U_test có "
        "tập phim ẩn cần dự đoán ở tập kiểm thử là R_u ≠ ∅, hệ thống loại bỏ toàn bộ các phim người đó đã xem "
        "trong quá khứ (gán điểm −∞ cho tập Train ∪ Val) rồi trích danh sách K phim mới có điểm cao nhất "
        "L_K(u) = (j_1, j_2, ..., j_K). Khi đó HitRate@K, Precision@K, Recall@K, NDCG@K và Độ phủ danh mục "
        "Coverage@K được tính theo các Công thức (5.2) – (5.6):"
    )
    add_omml_equation(
        doc,
        mt("HitRate@") + mr("K") + mt(" = ") + mfrac(mt("1"), mdelim(msub(mr("U"), mt("test")), "|", "|"))
        + mnary("∑", mr("u") + mt("∈") + msub(mr("U"), mt("test")), "",
                mt("𝕀") + mdelim(mdelim(msub(mr("L"), mr("K")) + mdelim(mr("u")) + mt(" ∩ ") + msub(mr("R"), mr("u")), "|", "|") + mt(" > 0")))
        + mt(",     ")
        + mt("Precision@") + mr("K") + mt(" = ") + mfrac(mt("1"), mdelim(msub(mr("U"), mt("test")), "|", "|"))
        + mnary("∑", mr("u") + mt("∈") + msub(mr("U"), mt("test")), "",
                mfrac(mdelim(msub(mr("L"), mr("K")) + mdelim(mr("u")) + mt(" ∩ ") + msub(mr("R"), mr("u")), "|", "|"), mr("K"))),
        "5.2",
    )
    add_omml_equation(
        doc,
        mt("Recall@") + mr("K") + mt(" = ") + mfrac(mt("1"), mdelim(msub(mr("U"), mt("test")), "|", "|"))
        + mnary("∑", mr("u") + mt("∈") + msub(mr("U"), mt("test")), "",
                mfrac(mdelim(msub(mr("L"), mr("K")) + mdelim(mr("u")) + mt(" ∩ ") + msub(mr("R"), mr("u")), "|", "|"),
                      mdelim(msub(mr("R"), mr("u")), "|", "|"))),
        "5.3",
    )
    add_omml_equation(
        doc,
        mt("NDCG@") + mr("K") + mt(" = ") + mfrac(mt("1"), mdelim(msub(mr("U"), mt("test")), "|", "|"))
        + mnary("∑", mr("u") + mt("∈") + msub(mr("U"), mt("test")), "",
                mfrac(
                    mnary("∑", mr("r") + mt("=1"), mr("K"),
                          mfrac(mt("𝕀") + mdelim(msub(mr("j"), mr("r")) + mt(" ∈ ") + msub(mr("R"), mr("u"))),
                                msub(mt("log"), mt("2")) + mdelim(mr("r") + mt(" + 1")))),
                    mnary("∑", mr("r") + mt("=1"), mt("min") + mdelim(mr("K") + mt(",|") + msub(mr("R"), mr("u")) + mt("|")),
                          mfrac(mt("1"), msub(mt("log"), mt("2")) + mdelim(mr("r") + mt(" + 1")))),
                )),
        "5.4",
    )
    add_omml_equation(
        doc,
        mt("Coverage@") + mr("K") + mt(" = ")
        + mfrac(
            mdelim(mnary("⋃", mr("u") + mt("∈") + mr("U"), "", msub(mr("L"), mr("K")) + mdelim(mr("u"))), "|", "|"),
            mdelim(mr("I"), "|", "|"),
        ),
        "5.5",
    )

    add_para(
        doc,
        "Trước khi chạy thực nghiệm chính thức, toàn bộ các công thức độ đo trên cùng quy trình chia dữ liệu và "
        "xuất chỉ mục đã được kiểm định tự động qua 10 bài kiểm thử đơn vị (python -m unittest discover -s tests -v), "
        "đạt kết quả 10/10 OK (sai lệch giữa FactorizedTopK của TFRS và công thức ma trận NumPy dưới 10^{-3})."
    )

    # ---------------- 5.2 ----------------
    add_h2(doc, "5.2. Phân tích quá trình hội tụ Loss và Validation FactorizedTopK")
    add_para(
        doc,
        "Hình 5.1 đối sánh trực tiếp quỹ đạo học qua các epoch trên tập Validation giữa mô hình Two-Tower gốc "
        "của hướng dẫn TFRS (đường nét đứt màu đỏ) và mô hình Two-Tower đề xuất có hiệu chỉnh thiên lệch Log-Q "
        "(đường liền nét màu xanh dương). Biểu đồ này cung cấp bằng chứng trực quan cực kỳ rõ nét về điểm nghẽn "
        "của In-Batch Softmax thuần túy:"
    )

    add_figure(
        doc,
        fig_dir / "fig_ch5_vanilla_vs_logq.png",
        "Hình 5.1: Đối sánh đường cong Validation FactorizedTopK (Top-10 & Top-100) giữa TFRS gốc và mô hình đề xuất",
        width_cm=14.0,
    )

    add_para(
        doc,
        "Ở mô hình TFRS gốc (Adagrad lr = 0,1, không hiệu chỉnh Log-Q), ngay sau Epoch 1 đạt 3,42% (Top-10) và "
        "27,33% (Top-100), độ chính xác Validation lao dốc không phanh ở tất cả các chu kỳ tiếp theo (xuống chỉ "
        "còn 1,24% ở Top-10 và 19,78% ở Top-100 tại Epoch 6). Nguyên nhân là càng học lâu, các bộ phim phổ "
        "biến xuất hiện nhiều trong lô càng bị đẩy điểm tương đồng xuống âm sâu bởi mẫu số Softmax chưa hiệu "
        "chỉnh. Trái ngược hoàn toàn, mô hình Two-Tower đề xuất (Adam + Log-Q + loại Accidental Hits + L2) tăng "
        "trưởng bền vững từ Epoch 1 và hội tụ ổn định tại Epoch 6 với Top-10 đạt 5,80% và Top-100 vượt mốc "
        "36%–38%. Hình 5.2 thể hiện chi tiết hơn sự giảm đồng bộ, mượt mà của cả Train Loss lẫn Validation Loss "
        "của mô hình đề xuất, chứng minh mạng học được quy luật tổng quát thay vì học vẹt."
    )

    add_figure(
        doc,
        fig_dir / "fig_two_tower_history.png",
        "Hình 5.2: Diễn biến hàm mất mát Train/Validation và các đường FactorizedTopK của mô hình Two-Tower đề xuất",
        width_cm=14.0,
    )

    # ---------------- 5.3 ----------------
    add_h2(doc, "5.3. Kết quả đánh giá định lượng FactorizedTopK và Độ đo xếp hạng thực tế")
    rnd_s = results["baselines"]["random"]
    pop_s = results["baselines"]["popularity"]
    tt_va = results["two_tower_vanilla"]["summary"]
    tt_id = results["two_tower_id"]["summary"]
    tt_ft = results["two_tower_features"]["summary"]

    add_styled_table(
        doc,
        headers=["Mô hình đối sánh", "Top-1", "Top-5", "Top-10", "Top-50", "Top-100"],
        rows=[
            ["Ngẫu nhiên (Random)", _fmt_ms(rnd_s["test_top_1"]), _fmt_ms(rnd_s["test_top_5"]),
             _fmt_ms(rnd_s["test_top_10"]), _fmt_ms(rnd_s["test_top_50"]), _fmt_ms(rnd_s["test_top_100"])],
            ["Phổ biến nhất (Popularity)", _fmt_ms(pop_s["test_top_1"]), _fmt_ms(pop_s["test_top_5"]),
             _fmt_ms(pop_s["test_top_10"]), _fmt_ms(pop_s["test_top_50"]), _fmt_ms(pop_s["test_top_100"])],
            ["Two-Tower gốc (TFRS mặc định)", _fmt_ms(tt_va["test_top_1"]), _fmt_ms(tt_va["test_top_5"]),
             _fmt_ms(tt_va["test_top_10"]), _fmt_ms(tt_va["test_top_50"]), _fmt_ms(tt_va["test_top_100"])],
            ["**Two-Tower đề xuất (ID + Log-Q)**", _fmt_ms(tt_id["test_top_1"]), f"**{_fmt_ms(tt_id['test_top_5'])}**",
             f"**{_fmt_ms(tt_id['test_top_10'])}**", _fmt_ms(tt_id["test_top_50"]), _fmt_ms(tt_id["test_top_100"])],
            ["**Two-Tower + Đặc trưng phụ**", _fmt_ms(tt_ft["test_top_1"]), _fmt_ms(tt_ft["test_top_5"]),
             _fmt_ms(tt_ft["test_top_10"]), f"**{_fmt_ms(tt_ft['test_top_50'])}**", f"**{_fmt_ms(tt_ft['test_top_100'])}**"],
        ],
        caption_text="Bảng 5.2: Bảng so sánh độ đo chuẩn FactorizedTopK trên tập Test độc lập (Trung bình ± SD qua 5 seed)",
        col_widths_cm=[4.5, 2.1, 2.2, 2.2, 2.2, 2.3],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 5,
        font_pt=10.0,
    )

    add_figure(
        doc,
        fig_dir / "fig_model_comparison.png",
        "Hình 5.3: Biểu đồ so sánh độ chính xác FactorizedTopK trên tập Test giữa các mô hình cơ sở và hai mô hình đề xuất",
        width_cm=13.8,
    )

    add_styled_table(
        doc,
        headers=["Mô hình đối sánh", "HitRate@10", "Precision@10", "Recall@10", "NDCG@10", "Recall@50", "NDCG@50"],
        rows=[
            ["Ngẫu nhiên (Random)", _fmt_ms(rnd_s["filtered_hit@10"]), _fmt_ms(rnd_s["filtered_precision@10"]),
             _fmt_ms(rnd_s["filtered_recall@10"]), _fmt_ms(rnd_s["filtered_ndcg@10"]),
             _fmt_ms(rnd_s["filtered_recall@50"]), _fmt_ms(rnd_s["filtered_ndcg@50"])],
            ["Phổ biến nhất (Popularity)", _fmt_ms(pop_s["filtered_hit@10"]), _fmt_ms(pop_s["filtered_precision@10"]),
             _fmt_ms(pop_s["filtered_recall@10"]), _fmt_ms(pop_s["filtered_ndcg@10"]),
             _fmt_ms(pop_s["filtered_recall@50"]), _fmt_ms(pop_s["filtered_ndcg@50"])],
            ["Two-Tower gốc (TFRS mặc định)", _fmt_ms(tt_va["filtered_hit@10"]), _fmt_ms(tt_va["filtered_precision@10"]),
             _fmt_ms(tt_va["filtered_recall@10"]), _fmt_ms(tt_va["filtered_ndcg@10"]),
             _fmt_ms(tt_va["filtered_recall@50"]), _fmt_ms(tt_va["filtered_ndcg@50"])],
            ["**Two-Tower đề xuất (ID + Log-Q)**", _fmt_ms(tt_id["filtered_hit@10"]),
             _fmt_ms(tt_id["filtered_precision@10"]), _fmt_ms(tt_id["filtered_recall@10"]),
             _fmt_ms(tt_id["filtered_ndcg@10"]), _fmt_ms(tt_id["filtered_recall@50"]),
             _fmt_ms(tt_id["filtered_ndcg@50"])],
            ["**Two-Tower + Đặc trưng phụ**", f"**{_fmt_ms(tt_ft['filtered_hit@10'])}**",
             f"**{_fmt_ms(tt_ft['filtered_precision@10'])}**", f"**{_fmt_ms(tt_ft['filtered_recall@10'])}**",
             f"**{_fmt_ms(tt_ft['filtered_ndcg@10'])}**", f"**{_fmt_ms(tt_ft['filtered_recall@50'])}**",
             f"**{_fmt_ms(tt_ft['filtered_ndcg@50'])}**"],
        ],
        caption_text="Bảng 5.3: Bảng so sánh các chỉ số xếp hạng thực tế sau khi lọc bỏ phim người dùng đã xem (5 seed)",
        col_widths_cm=[3.3, 2.05, 2.25, 1.98, 1.97, 1.98, 1.97],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 6,
        font_pt=9.0,
    )

    add_figure(
        doc,
        fig_dir / "fig_filtered_metrics.png",
        "Hình 5.4: Biểu đồ đối sánh Recall@K và NDCG@K (đã lọc phim đã xem) tại các ngưỡng K = 10, 50, 100",
        width_cm=14.0,
    )

    add_para(
        doc,
        "Phân tích chi tiết các số liệu tại Bảng 5.2, Bảng 5.3 cùng Hình 5.3 và Hình 5.4 cho thấy sự vượt trội "
        "toàn diện của hai mô hình Two-Tower do nhóm phát triển:"
    )
    add_bullet(
        doc,
        "Kiểm chứng độ chuẩn xác của mốc sàn: ",
        f"Mô hình Random đạt Test Top-10 = {_fmt_m(rnd_s['test_top_10'])} và Top-100 = {_fmt_m(rnd_s['test_top_100'])}, "
        "trùng khớp sát sao với kỳ vọng lý thuyết 10/1682 = 0,59% và 100/1682 = 5,95% từ Công thức (2.1)."
    )
    add_bullet(
        doc,
        "Đột phá trên độ đo chuẩn FactorizedTopK: ",
        f"Trong khi Two-Tower gốc của TFRS chỉ đạt Top-10 = {_fmt_m(tt_va['test_top_10'])} và Top-100 = "
        f"{_fmt_m(tt_va['test_top_100'])} (thấp hơn Popularity Baseline ở mức {_fmt_m(pop_s['test_top_10'])} và "
        f"{_fmt_m(pop_s['test_top_100'])}), mô hình Two-Tower đề xuất (ID + Log-Q) nâng Top-10 lên "
        f"{_fmt_m(tt_id['test_top_10'])} (+65,5% tương đối so với TFRS gốc) và bản Đa đặc trưng nâng Top-100 "
        f"lên tới {_fmt_m(tt_ft['test_top_100'])} (+40,7% tương đối so với TFRS gốc và +8,52 điểm phần trăm so "
        "với Popularity Baseline)."
    )
    add_bullet(
        doc,
        "Chất lượng gợi ý thực tế khi lọc phim đã xem (Bảng 5.3): ",
        "Khi loại trừ các phim người dùng đã xem trong tập Train ∪ Val để chỉ gợi ý phim mới, sự khác biệt về "
        "khả năng cá nhân hóa càng trở nên áp đảo: mô hình Two-Tower + Đặc trưng phụ đạt HitRate@10 = "
        f"{_fmt_m(tt_ft['filtered_hit@10'])} (tăng gần 10 điểm phần trăm so với 76,34% của Popularity và tăng "
        "16,8 điểm phần trăm so với 69,48% của TFRS gốc). Đặc biệt, chỉ số chất lượng thứ tự xếp hạng NDCG@10 "
        f"tăng vọt từ {_fmt_m(pop_s['filtered_ndcg@10'])} (Popularity) lên {_fmt_m(tt_ft['filtered_ndcg@10'])} "
        "(tăng tương đối +56,7%) và Recall@50 đạt tới 47,30% — thu hồi được gần một nửa tổng số bộ phim người "
        "dùng thực sự xem trong tương lai chỉ với danh sách 50 ứng viên."
    )

    # ---------------- 5.4 ----------------
    add_h2(doc, "5.4. Nghiên cứu cắt bỏ (Ablation Study) và khảo sát chiều không gian nhúng")
    ab_no = results["ablation_adam_nologq"]["summary"]
    ab_lq = results["ablation_adam_logq_only"]["summary"]

    add_para(
        doc,
        "Để trả lời câu hỏi khoa học “thành phần kỹ thuật nào thực sự tạo nên bước nhảy vọt hiệu năng?”, Bảng "
        "5.4 và Hình 5.5 trình bày kết quả nghiên cứu cắt bỏ (Ablation Study) qua 5 cấu hình nối tiếp nhau trên "
        "cùng số chiều nhúng d = 32:"
    )

    add_styled_table(
        doc,
        headers=["Cấu hình thử nghiệm (Ablation Study, d = 32)", "Params", "Epoch đỉnh", "Test Top-10", "Test Top-100", "Filtered NDCG@10"],
        rows=[
            ["(1) TFRS gốc: Adagrad(0.1), bs=8192, không Log-Q", f"{tt_va['n_params']:,}",
             _fmt_m(tt_va["best_epoch"], scale=1, digits=1), _fmt_ms(tt_va["test_top_10"]),
             _fmt_ms(tt_va["test_top_100"]), _fmt_ms(tt_va["filtered_ndcg@10"])],
            ["(2) Đổi sang Adam(0.002), bs=2048, không Log-Q", f"{ab_no['n_params']:,}",
             _fmt_m(ab_no["best_epoch"], scale=1, digits=1), _fmt_ms(ab_no["test_top_10"]),
             _fmt_ms(ab_no["test_top_100"]), _fmt_ms(ab_no["filtered_ndcg@10"])],
            ["(3) Adam(0.002) + Hiệu chỉnh thiên lệch Log-Q", f"{ab_lq['n_params']:,}",
             _fmt_m(ab_lq["best_epoch"], scale=1, digits=1), _fmt_ms(ab_lq["test_top_10"]),
             _fmt_ms(ab_lq["test_top_100"]), _fmt_ms(ab_lq["filtered_ndcg@10"])],
            ["(4) + Loại Accidental Hits + L2=1e-6 (Đề xuất ID)", f"{tt_id['n_params']:,}",
             _fmt_m(tt_id["best_epoch"], scale=1, digits=1), f"**{_fmt_ms(tt_id['test_top_10'])}**",
             _fmt_ms(tt_id["test_top_100"]), _fmt_ms(tt_id["filtered_ndcg@10"])],
            ["(5) + Đặc trưng phụ User & 19 Thể loại phim", f"{tt_ft['n_params']:,}",
             _fmt_m(tt_ft["best_epoch"], scale=1, digits=1), _fmt_ms(tt_ft["test_top_10"]),
             f"**{_fmt_ms(tt_ft['test_top_100'])}**", f"**{_fmt_ms(tt_ft['filtered_ndcg@10'])}**"],
        ],
        caption_text="Bảng 5.4: Kết quả nghiên cứu cắt bỏ (Ablation Study) bóc tách đóng góp của từng kỹ thuật cải tiến",
        col_widths_cm=[5.2, 1.8, 1.8, 2.2, 2.3, 2.2],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 5,
        font_pt=9.8,
    )

    add_figure(
        doc,
        fig_dir / "fig_ch5_ablation_bars.png",
        "Hình 5.5: Biểu đồ định lượng mức cải thiện FactorizedTopK Top-100 và NDCG@10 qua 5 cấp độ Ablation Study",
        width_cm=14.0,
    )

    add_para(
        doc,
        "Từ Bảng 5.4 và Hình 5.5 rút ra ba nhận định xác đáng: (i) Nếu chỉ thay Adagrad sang Adam ở cấu hình (2) "
        "mà không có Log-Q, mô hình vẫn dừng sớm ngay quanh Epoch 1–2 và bị kẹt ở mức NDCG@10 ≈ 18%–19%; (ii) "
        "Khi bổ sung hiệu chỉnh Log-Q ở cấu hình (3), mô hình lập tức thoát khỏi thiên lệch phạt phim phổ biến, "
        "đẩy Top-100 vọt lên trên 36% và NDCG@10 vượt mốc 32%; (iii) Việc kết hợp thêm loại bỏ Accidental Hits, "
        "điều chuẩn L2 ở cấu hình (4) và đặc trưng nhân khẩu học + 19 thể loại phim ở cấu hình (5) tiếp tục nâng "
        "Test Top-100 lên đỉnh 38,06% và Filtered NDCG@10 lên đỉnh 33,96%."
    )

    dim_rows = []
    for d in results["dims"]:
        ds = results["dim_ablation"][str(d)]
        mark = "**" if d == 32 else ""
        dim_rows.append([
            f"{mark}d = {d}{mark}",
            f"{ds['n_params']:,}",
            _fmt_m(ds["best_epoch"], scale=1, digits=1),
            f"{ds['train_time_sec']['mean']:.1f} s",
            f"{mark}{_fmt_ms(ds['test_top_10'])}{mark}",
            f"{mark}{_fmt_ms(ds['test_top_100'])}{mark}",
            f"{mark}{_fmt_ms(ds['filtered_recall@10'])}{mark}",
        ])
    add_styled_table(
        doc,
        headers=["Chiều nhúng d", "Số tham số", "Epoch đỉnh", "Thời gian train", "Test Top-10", "Test Top-100", "Filtered Recall@10"],
        rows=dim_rows,
        caption_text="Bảng 5.5: Khảo sát ảnh hưởng của số chiều vector nhúng d ∈ {8, 16, 32, 64, 128} trên tập Test (5 seed)",
        col_widths_cm=[2.0, 2.0, 1.7, 2.1, 2.5, 2.6, 2.6],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER] * 7,
        font_pt=9.8,
    )

    add_figure(
        doc,
        fig_dir / "fig_dim_ablation.png",
        "Hình 5.6: Biểu đồ khảo sát ảnh hưởng của số chiều nhúng d tới độ chính xác truy xuất và quy mô tham số",
        width_cm=14.0,
    )

    add_para(
        doc,
        "Kết quả khảo sát chiều nhúng tại Bảng 5.5 và Hình 5.6 chỉ ra đường cong đánh đổi kinh điển của học "
        "sâu: khi tăng d từ 8 → 16 → 32, cả Test Top-100 (từ 35,89% lên 36,23%) và Filtered Recall@10 (từ "
        "16,97% lên 17,56%) đều tăng rõ rệt. Tuy nhiên khi nâng tiếp lên d = 64 (168.128 tham số) và d = 128 "
        "(336.256 tham số), Test Top-100 giảm nhẹ xuống 35,94% và 35,33% do số lượng tham số phình gấp 4 lần "
        "trên tập Train 72.000 mẫu gây quá khớp sớm (epoch đỉnh rút ngắn xuống còn 3,6). Do đó, d = 32 là cấu "
        "hình tối ưu cả về độ chính xác lẫn chi phí lưu trữ."
    )

    # ---------------- 5.5 ----------------
    add_h2(doc, "5.5. Phân tích hiệu ứng đuôi dài, không gian nhúng t-SNE và Demo gợi ý thực tế")
    cov = extras["coverage_top10"]

    add_styled_table(
        doc,
        headers=["Mô hình đối sánh", "Hit@50 nhóm Head", "Hit@50 nhóm Mid", "Hit@50 nhóm Tail", "Số phim ở Top-10", "Coverage@10"],
        rows=[
            ["Phổ biến nhất (Popularity)", _fmt_ms(pop_s["bucket_head_hit50"]),
             _fmt_ms(pop_s["bucket_mid_hit50"]), _fmt_ms(pop_s["bucket_tail_hit50"]),
             f"{cov['popularity']['distinct_items']} / 1.682", f"{cov['popularity']['coverage']*100:.2f}%"],
            ["Two-Tower gốc (TFRS mặc định)", _fmt_ms(tt_va["bucket_head_hit50"]),
             _fmt_ms(tt_va["bucket_mid_hit50"]), _fmt_ms(tt_va["bucket_tail_hit50"]),
             f"{cov['two_tower_vanilla']['distinct_items']} / 1.682", f"{cov['two_tower_vanilla']['coverage']*100:.2f}%"],
            ["**Two-Tower đề xuất (ID + Log-Q)**", _fmt_ms(tt_id["bucket_head_hit50"]),
             _fmt_ms(tt_id["bucket_mid_hit50"]), _fmt_ms(tt_id["bucket_tail_hit50"]),
             f"{cov['two_tower_id']['distinct_items']} / 1.682", f"{cov['two_tower_id']['coverage']*100:.2f}%"],
            ["**Two-Tower + Đặc trưng phụ**", f"**{_fmt_ms(tt_ft['bucket_head_hit50'])}**",
             f"**{_fmt_ms(tt_ft['bucket_mid_hit50'])}**", _fmt_ms(tt_ft["bucket_tail_hit50"]),
             f"**{cov['two_tower_features']['distinct_items']} / 1.682**", f"**{cov['two_tower_features']['coverage']*100:.2f}%**"],
        ],
        caption_text="Bảng 5.6: Phân tích khả năng thu hồi theo 3 phân khúc độ phổ biến (Head/Mid/Tail) và Độ phủ danh mục",
        col_widths_cm=[4.0, 2.3, 2.3, 2.3, 2.25, 2.35],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.CENTER] * 5,
        font_pt=9.5,
    )

    add_figure(
        doc,
        fig_dir / "fig_longtail_coverage.png",
        "Hình 5.7: Đối sánh tỉ lệ thu hồi trên 3 phân khúc độ phổ biến phim và Độ phủ danh mục Coverage@10",
        width_cm=14.0,
    )

    add_para(
        doc,
        "Bảng 5.6 và Hình 5.7 giải thích rất sâu sắc ưu thế của việc tích hợp đặc trưng phụ (nhân khẩu học + "
        "19 thể loại phim): Popularity Baseline đạt 42,20% trên nhóm phim bom tấn Head nhưng bằng 0,00% tuyệt "
        f"đối trên cả hai nhóm Mid và Tail, chỉ giới thiệu quẩn quanh {cov['popularity']['distinct_items']} bộ "
        "phim (2,62% kho phim). Bản Two-Tower Chỉ-ID + Log-Q nâng tỉ lệ trúng nhóm Head lên 55,81% và mở rộng "
        "Coverage@10 lên 143 phim (gấp 3,25 lần Popularity). Khi bổ sung thêm đặc trưng phụ, mô hình không chỉ "
        "đạt đỉnh ở nhóm Head (56,53%) mà còn tăng khả năng thu hồi nhóm phim tầm trung Mid gấp 3,3 lần (từ "
        "3,34% lên 11,10%) và mở rộng độ phủ danh mục lên tới 308 bộ phim khác nhau ở Top-10 (gấp 7,0 lần "
        "Popularity Baseline), chứng minh đặc trưng thể loại giúp lan tỏa tín hiệu sang các phim ít lượt xem."
    )

    add_para(
        doc,
        f"Tiếp theo, Hình 5.8 trực quan hóa phép chiếu giảm chiều t-SNE (chuẩn hóa Cosine) của {extras['tsne_n_items']} "
        "vector nhúng phim 32 chiều học được từ mô hình Two-Tower Chỉ-ID, kết hợp bảng truy vấn Top-4 bộ phim "
        "gần nhất theo độ tương đồng Cosine tại Bảng 5.7. Dù mô hình Chỉ-ID hoàn toàn không được cung cấp cột "
        "thể loại trong lúc huấn luyện, không gian nhúng tự động hình thành cấu trúc ngữ nghĩa rất chặt chẽ: "
        "truy vấn Star Wars (1977) trả về đúng bộ đôi phần tiếp theo Return of the Jedi (0,85), The Empire "
        "Strikes Back (0,75) và Raiders of the Lost Ark (0,73); truy vấn phim hoạt hình Toy Story (1995) tìm ra "
        "Aladdin, Beauty and the Beast; còn truy vấn phim kinh dị Scream (1996) gom đúng nhóm I Know What You "
        "Did Last Summer."
    )

    add_figure(
        doc,
        fig_dir / "fig_embedding_tsne.png",
        "Hình 5.8: Hình chiếu t-SNE (theo góc Cosine) của không gian vector nhúng phim 32 chiều tô màu theo thể loại",
        width_cm=12.6,
    )

    nn_rows = [
        [q_title, "; ".join(f"{x['title']} ({x['cosine']:.2f})" for x in nlist[:4])]
        for q_title, nlist in extras["neighbors"].items()
    ]
    add_styled_table(
        doc,
        headers=["Bộ phim truy vấn gốc", "Top-4 bộ phim có vector nhúng gần nhất (kèm hệ số tương đồng Cosine)"],
        rows=nn_rows,
        caption_text="Bảng 5.7: Kết quả truy vấn phim tương tự (Item-to-Item) trong không gian vector nhúng 32 chiều",
        col_widths_cm=[4.2, 11.3],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=10.2,
    )

    lat = results["serving_latency"]
    add_para(
        doc,
        "Cuối cùng, để kiểm chứng khả năng vận hành thực tế ở khâu triển khai Demo, nhóm đo tốc độ suy luận "
        "của gói chỉ mục BruteForce SavedModel và kiểm tra định tính danh sách gợi ý trên các người dùng thực "
        f"tế (Hình 5.9 và Bảng 5.8). Độ trễ suy luận trung bình đạt {lat['single_query_ms']:.2f} ms cho một "
        f"người dùng đơn lẻ và chỉ mất {lat['batch_943_users_ms']:.2f} ms để sinh đồng loạt Top-10 gợi ý cho "
        "toàn bộ 943 người dùng trên CPU."
    )

    add_figure(
        doc,
        fig_dir / "fig_ch5_demo_user42.png",
        "Hình 5.9: Trực quan hóa danh sách Top-10 phim mới gợi ý cho User #42 và các mục đoán trúng tập kiểm thử",
        width_cm=13.6,
    )

    case_rows = []
    for uid_str in ("42", "196", "13"):
        qd = results["qualitative"][uid_str]
        fav_txt = ", ".join(f"{x['title']} ({x['rating']}★)" for x in qd["favorites"][:3])
        tt_hits = sum(1 for x in qd["two_tower"] if x["hit"])
        pop_hits = sum(1 for x in qd["popularity"] if x["hit"])
        tt_txt = ", ".join(f"{x['title']}{' [✓]' if x['hit'] else ''}" for x in qd["two_tower"][:5])
        case_rows.append([
            f"User #{uid_str}\n({qd['gender']}, {qd['age']} tuổi,\n{qd['occupation']})",
            fav_txt,
            tt_txt,
            f"Two-Tower: {tt_hits}/10\nPopularity: {pop_hits}/10",
        ])
    add_styled_table(
        doc,
        headers=["Hồ sơ User", "Phim yêu thích trong quá khứ (Train)", "Top-5 phim mới gợi ý ([✓] = trúng Test)", "Số mục trúng Top-10"],
        rows=case_rows,
        caption_text="Bảng 5.8: Nghiên cứu tình huống (Case Study) kết quả gợi ý cá nhân hóa trên 3 người dùng thực tế",
        col_widths_cm=[2.7, 4.3, 5.8, 2.7],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                    WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER],
        font_pt=9.8,
    )

    add_para(
        doc,
        "Phân tích lỗi và giới hạn tự nhiên của bài toán truy xuất: Quan sát Hình 5.9 và Bảng 5.8, với User #42 "
        "(nam, 30 tuổi, yêu thích dòng phiêu lưu – kinh điển như Raiders of the Lost Ark, Shawshank Redemption, "
        "Toy Story), mô hình gợi ý chính xác 3 bộ phim nằm trong tập kiểm thử bị ẩn đi (Raiders of the Lost Ark, "
        "Back to the Future, Forrest Gump). Các bộ phim còn lại trong Top-10 (như The Godfather, Pulp Fiction, "
        "Braveheart) dù không xuất hiện trong 20% dữ liệu kiểm thử của User #42 nhưng xét về mặt ngữ nghĩa điện "
        "ảnh lại hoàn toàn khớp với thị hiếu của người dùng này — trong thực tế đánh giá ngoại tuyến (offline "
        "evaluation), những mục chưa xem này bị tính là “không trúng” (unobserved positives), giải thích vì sao "
        "Precision@10 của mọi hệ gợi ý trên dữ liệu lịch sử luôn có ngưỡng trần tự nhiên dưới 30%–40%. Ngoài ra, "
        "với 141 bộ phim siêu hiếm chỉ có đúng 1 lượt đánh giá trong toàn bộ dữ liệu (nhóm Tail cực đoan), nếu "
        "lượt đánh giá duy nhất đó rơi vào tập Test thì tập Train có 0 quan sát cho mã ID đó, khiến bản Chỉ-ID "
        "không thể thu hồi (Hit@50 nhóm Tail = 0,14%), và ngay cả khi có 19 thể loại phim hỗ trợ thì tỉ lệ thu "
        "hồi nhóm Tail cũng mới đạt 1,30% do thiếu mô tả nội dung chi tiết (tóm tắt cốt truyện, đạo diễn, diễn viên)."
    )


def build_chapter6_and_backmatter(doc):
    """CHƯƠNG 6: KẾT LUẬN, PHỤ LỤC 1 & 2, TÀI LIỆU THAM KHẢO."""
    add_chapter(doc, "CHƯƠNG 6: KẾT LUẬN", page_break=True)

    add_h2(doc, "6.1. Kết quả đạt được")
    add_para(
        doc,
        "Đối chiếu với các mục tiêu lý thuyết, kỹ thuật và định lượng đề ra ở Chương 1, Nhóm 9 đã hoàn thành "
        "trọn vẹn đề tài Bài tập lớn với những kết quả nổi bật sau:"
    )
    add_bullet(
        doc,
        "Hoàn thiện hệ thống lý thuyết và phát hiện cải tiến thuật toán cốt lõi: ",
        "Hệ thống hóa đầy đủ cơ sở toán học của mạng Hai tháp (Two-Tower Retrieval) bằng Vector nhúng trên thư "
        "viện TensorFlow Recommenders. Phân tích rõ và chứng minh bằng thực nghiệm hiện tượng suy giảm độ chính "
        "xác sau Epoch 1 của cấu hình TFRS cơ sở do thiên lệch In-Batch Softmax trên phân bố đuôi dài, từ đó "
        "khắc phục triệt để bằng kỹ thuật hiệu chỉnh Log-Q, loại bỏ Accidental Hits và điều chuẩn L2."
    )
    add_bullet(
        doc,
        "Vượt toàn bộ mục tiêu định lượng trên 5 hạt giống độc lập: ",
        "Mô hình Two-Tower đề xuất nâng FactorizedTopK Top-10 từ 3,28% (TFRS gốc) lên 5,43% (+65,5%) và bản Đa "
        "đặc trưng nâng Top-100 từ 27,05% lên 38,06% (+40,7%), vượt xa Popularity Baseline (29,54%). Trên bài "
        "toán gợi ý phim mới đã lọc mục đã xem, mô hình đạt HitRate@10 = 86,29%, NDCG@10 = 33,96% (+56,7% so "
        "với Popularity) và mở rộng độ phủ danh mục gấp 7,0 lần (308 phim so với 44 phim), trong khi chỉ sử "
        "dụng chưa tới 89.000 tham số."
    )
    add_bullet(
        doc,
        "Xây dựng phần mềm mô-đun hóa chất lượng cao và đóng gói phục vụ thời gian thực: ",
        "Hoàn thiện cây chương trình chuẩn kỹ thuật (src/, main.py, tests/, notebooks/), vượt qua 10/10 bài "
        "kiểm thử đơn vị tự động, xuất thành công gói chỉ mục BruteForce SavedModel có độ trễ suy luận chỉ "
        "0,33 ms/truy vấn trên CPU và cung cấp bộ 3 Jupyter/Colab Notebooks sẵn sàng cho trình diễn thực tế."
    )

    add_h2(doc, "6.2. Hạn chế")
    add_bullet(
        doc,
        "Chưa khai thác trình tự thời gian động của hành vi xem phim: ",
        "Mô hình Hai tháp hiện tại biểu diễn sở thích người dùng như một vector tĩnh tổng hợp từ toàn bộ quá "
        "khứ, chưa mô hình hóa sự thay đổi thị hiếu ngắn hạn theo chuỗi trình tự thời gian (sequential dynamics)."
    )
    add_bullet(
        doc,
        "Giới hạn thông tin ở nhóm phim siêu hiếm (Extreme Cold-Start / Tail): ",
        "Bộ dữ liệu MovieLens 100K chỉ cung cấp 19 cờ thể loại nhị phân khá thô mà không có tóm tắt nội dung "
        "kịch bản, diễn viên, đạo diễn hay ảnh poster, nên khả năng phân biệt chi tiết các bộ phim chỉ có 1–2 "
        "lượt đánh giá vẫn còn hạn chế."
    )
    add_bullet(
        doc,
        "Phạm vi mới dừng ở giai đoạn Truy xuất (Retrieval) và Demo CLI/Notebook: ",
        "Hệ thống chưa ghép nối thêm tầng Xếp hạng giai đoạn 2 (Ranking dự đoán điểm sao cụ thể) và chưa xây "
        "dựng giao diện Web hoàn chỉnh cho người dùng cuối."
    )

    add_h2(doc, "6.3. Hướng phát triển")
    add_bullet(
        doc,
        "Xây dựng kiến trúc Hai giai đoạn & Đa nhiệm (Multi-task Retrieval + Ranking): ",
        "Kết hợp thêm mô hình giai đoạn 2 sử dụng mạng tương tác chéo đặc trưng Deep & Cross Network "
        "(tfrs.layers.dcn.Cross) và tác vụ tfrs.tasks.Ranking để đồng thời tối ưu khả năng truy xuất ứng viên "
        "và độ chính xác dự đoán điểm đánh giá (RMSE)."
    )
    add_bullet(
        doc,
        "Ứng dụng mô hình truy xuất tuần tự (Sequential Recommender): ",
        "Khai thác trường timestamp để đưa chuỗi lịch sử K bộ phim gần nhất của người dùng qua mạng GRU hoặc "
        "Transformer (SASRec / BERT4Rec) ở nhánh Tháp truy vấn nhằm dự đoán chính xác bộ phim kế tiếp."
    )
    add_bullet(
        doc,
        "Mở rộng lên quy mô lớn với chỉ mục ScaNN và triển khai ứng dụng Web: ",
        "Mở rộng huấn luyện lên bộ dữ liệu MovieLens 1M / 25M tích hợp vector văn bản tóm tắt phim từ mô hình "
        "ngôn ngữ, thay thế chỉ mục bằng tfrs.layers.factorized_top_k.ScaNN và triển khai dịch vụ API thực tế "
        "(FastAPI + giao diện Web Streamlit/React)."
    )

    # ======================================================================
    # PHỤ LỤC (GIỐNG MẪU BTL_TTNT: PHỤ LỤC 1 MÃ NGUỒN + PHỤ LỤC 2 PHÂN CÔNG 5 TUẦN)
    # ======================================================================
    add_chapter(doc, "PHỤ LỤC", page_break=True)

    add_h2(doc, "Phụ lục 1. Mã nguồn chính của hệ thống")
    add_para(
        doc,
        "Dưới đây trích dẫn mã nguồn cốt lõi định nghĩa kiến trúc hai tháp UserTower, ItemTower, lớp mô hình "
        "TwoTowerModel tích hợp hiệu chỉnh thiên lệch Log-Q trên TensorFlow Recommenders (src/models.py) và "
        "vòng lặp huấn luyện – lập chỉ mục BruteForce (src/engine.py):"
    )

    add_code_box(
        doc,
        "1. Định nghĩa kiến trúc UserTower, ItemTower và TwoTowerModel (tệp src/models.py):",
        """def item_sampling_probs(train_df, vocabs):
    counts = train_df["item_id"].astype(str).value_counts()
    c = counts.reindex(vocabs["item_id"]).fillna(0).values.astype("float64")
    p = c / c.sum()
    floor = p[p > 0].min()
    return np.concatenate([[floor], np.where(p > 0, p, floor)]).astype("float32")


def build_towers(vocabs, embedding_dim=32, use_features=False, l2=0.0):
    import tensorflow as tf
    reg = tf.keras.regularizers.l2(l2) if l2 > 0 else None

    class UserTower(tf.keras.Model):
        def __init__(self):
            super().__init__()
            self.id_lookup = tf.keras.layers.StringLookup(vocabulary=vocabs["user_id"], mask_token=None)
            self.id_emb = tf.keras.layers.Embedding(len(vocabs["user_id"]) + 1, embedding_dim,
                                                    embeddings_regularizer=reg)
            self.use_features = use_features
            if use_features:
                small = max(embedding_dim // 4, 4)
                self.occ_lookup = tf.keras.layers.StringLookup(vocabulary=vocabs["occupation"], mask_token=None)
                self.occ_emb = tf.keras.layers.Embedding(len(vocabs["occupation"]) + 1, small)
                self.gen_lookup = tf.keras.layers.StringLookup(vocabulary=vocabs["gender"], mask_token=None)
                self.gen_emb = tf.keras.layers.Embedding(len(vocabs["gender"]) + 1, small)
                self.age_lookup = tf.keras.layers.StringLookup(vocabulary=vocabs["age_bucket"], mask_token=None)
                self.age_emb = tf.keras.layers.Embedding(len(vocabs["age_bucket"]) + 1, small)
                self.proj = tf.keras.layers.Dense(embedding_dim)

        def call(self, features):
            uid = features["user_id"] if isinstance(features, dict) else features
            x = self.id_emb(self.id_lookup(uid))
            if not self.use_features:
                return x
            parts = [x,
                     self.occ_emb(self.occ_lookup(features["occupation"])),
                     self.gen_emb(self.gen_lookup(features["gender"])),
                     self.age_emb(self.age_lookup(features["age_bucket"]))]
            return self.proj(tf.concat(parts, axis=1))

    class ItemTower(tf.keras.Model):
        def __init__(self):
            super().__init__()
            self.id_lookup = tf.keras.layers.StringLookup(vocabulary=vocabs["item_id"], mask_token=None)
            self.id_emb = tf.keras.layers.Embedding(len(vocabs["item_id"]) + 1, embedding_dim,
                                                    embeddings_regularizer=reg)
            self.use_features = use_features
            if use_features:
                self.genre_dense = tf.keras.layers.Dense(max(embedding_dim // 2, 8), activation="relu")
                self.proj = tf.keras.layers.Dense(embedding_dim)

        def call(self, features):
            iid = features["item_id"] if isinstance(features, dict) else features
            x = self.id_emb(self.id_lookup(iid))
            if not self.use_features:
                return x
            return self.proj(tf.concat([x, self.genre_dense(features["genres"])], axis=1))

    return UserTower(), ItemTower()""",
    )

    add_code_box(
        doc,
        "2. Tác vụ Retrieval có hiệu chỉnh Log-Q, vòng lặp huấn luyện và chỉ mục BruteForce (src/models.py & src/engine.py):",
        """class TwoTowerModel(tfrs.Model):
    def __init__(self):
        super().__init__()
        self.user_model, self.item_model = user_model, item_model
        self.loss_task = tfrs.tasks.Retrieval(remove_accidental_hits=remove_accidental_hits)
        self.task = tfrs.tasks.Retrieval(
            metrics=tfrs.metrics.FactorizedTopK(
                candidates=items_ds.batch(128).map(item_model), ks=list(ks))
        )

    def compute_loss(self, features, training=False):
        u_emb = self.user_model(features)
        v_emb = self.item_model(features)
        kwargs = {}
        if probs is not None or remove_accidental_hits:
            idx = self.item_model.id_lookup(features["item_id"])
            if probs is not None:
                kwargs["candidate_sampling_probability"] = tf.gather(probs, idx)
            if remove_accidental_hits:
                kwargs["candidate_ids"] = idx
        loss = self.loss_task(u_emb, v_emb, compute_metrics=False, **kwargs)
        if not training:
            self.task(u_emb, v_emb, compute_metrics=True)
        return loss


def fit(model, train_ds, val_ds, epochs=25, lr=0.002, optimizer="adam", patience=5):
    monitor = "val_factorized_top_k/top_10_categorical_accuracy"
    opt = tf.keras.optimizers.Adam(learning_rate=lr) if optimizer == "adam" else tf.keras.optimizers.Adagrad(lr)
    model.compile(optimizer=opt)
    early = tf.keras.callbacks.EarlyStopping(monitor=monitor, mode="max",
                                             patience=patience, restore_best_weights=True)
    hist = model.fit(train_ds, validation_data=val_ds, epochs=epochs, callbacks=[early], verbose=0)
    history = {k: [float(x) for x in v] for k, v in hist.history.items()}
    history["best_epoch"] = int(np.argmax(history[monitor])) + 1
    return history


def build_brute_force_index(model, items_ds, k=10):
    index = tfrs.layers.factorized_top_k.BruteForce(model.user_model, k=k)
    ids = items_ds.map(lambda x: x["item_id"]).batch(100)
    embs = items_ds.batch(100).map(model.item_model)
    index.index_from_dataset(tf.data.Dataset.zip((ids, embs)))
    return index""",
    )

    add_h2(doc, "Phụ lục 2. Bảng phân công công việc nhóm")
    add_para(
        doc,
        "Quá trình thực hiện đề tài của 5 thành viên Nhóm 9 được triển khai bài bản theo kế hoạch 5 tuần làm "
        "việc, có kiểm tra chéo mã nguồn và đối chiếu số liệu thực nghiệm qua từng giai đoạn:"
    )

    schedule_rows = [
        ["1", "Cả nhóm (Nhóm 9)", "Thống nhất đề tài Hệ thống gợi ý phim (TFRS + MovieLens 100K), xác định mục tiêu & phạm vi", "Họp nhóm, phân tích yêu cầu học phần IT6094"],
        ["", "Nguyễn Việt Tiệp", "Thiết kế cây thư mục dự án Git, chuẩn hóa cấu hình chung và kế hoạch triển khai 5 tuần", "Thiết kế kiến trúc phần mềm mô-đun hóa"],
        ["", "Nguyễn Hoàng Nam", "Khảo sát các phương pháp gợi ý cơ sở (Random, Popularity, CF/MF) và hệ thống độ đo Top-K", "Nghiên cứu tài liệu & bài báo học thuật"],
        ["", "Nguyễn Duy Minh", "Nghiên cứu tài liệu gốc TensorFlow Recommenders, kiến trúc Hai tháp và tfrs.tasks.Retrieval", "Đọc mã nguồn & tutorials chính thức của TFRS"],
        ["", "Phan Hoài Nam", "Tìm hiểu kỹ thuật nhúng đặc trưng phụ (Featurization) và phương pháp thiết kế Ablation Study", "Tổng hợp lý thuyết Deep Recommenders"],
        ["", "Nguyễn Ngọc Sáng", "Tìm hiểu cơ chế lập chỉ mục truy xuất nhanh BruteForce / ScaNN và định dạng SavedModel", "Khảo sát quy trình Model Serving của TensorFlow"],
        ["2", "Nguyễn Việt Tiệp", "Cài đặt mô-đun tải, nạp MovieLens 100K, chia tập 72/8/20 và luồng tf.data.Dataset (src/data.py)", "Lập trình Python/Pandas/tf.data & tối ưu cache"],
        ["", "Nguyễn Hoàng Nam", "Cài đặt RandomBaseline, PopularityBaseline và bộ hàm tính độ đo NumPy có/không lọc mục đã xem", "Lập trình ma trận NumPy & kiểm tra biên"],
        ["", "Nguyễn Duy Minh", "Xây dựng lớp UserTower, ItemTower và TwoTowerModel nguyên mẫu trên thư viện TFRS", "Lập trình Keras Subclassing & TFRS API"],
        ["", "Phan Hoài Nam", "Phân tích khám phá dữ liệu (src/eda.py), xử lý age_bucket và mã hóa multi-hot 19 thể loại phim", "Thống kê dữ liệu & vẽ 6 biểu đồ EDA"],
        ["", "Nguyễn Ngọc Sáng", "Xây dựng giao diện dòng lệnh CLI (main.py) và khung Notebook chạy trên Google Colab", "Thiết kế argparse CLI & Jupyter Notebook"],
        ["3", "Nguyễn Việt Tiệp", "Rà soát tính toàn vẹn dữ liệu, phát hiện & xử lý 18 tiêu đề trùng tên bằng khóa chuẩn item_id", "Kiểm định dữ liệu tự động & review code"],
        ["", "Nguyễn Hoàng Nam", "Xây dựng bộ 10 kịch bản kiểm thử đơn vị (tests/test_pipeline.py) đối chiếu kết quả tính tay", "Kiểm thử phần mềm tự động với unittest"],
        ["", "Nguyễn Duy Minh", "Phát hiện suy giảm sau Epoch 1 của TFRS gốc; cài đặt hiệu chỉnh Log-Q & loại Accidental Hits", "Phân tích toán học & cải tiến hàm compute_loss"],
        ["", "Phan Hoài Nam", "Mở rộng nhánh Dense ghép đặc trưng nhân khẩu học + 19 thể loại và tinh chỉnh Adam + L2", "Thử nghiệm kiến trúc trên tập Validation"],
        ["", "Nguyễn Ngọc Sáng", "Cài đặt xuất/nạp chỉ mục BruteForce SavedModel và đo độ trễ suy luận thời gian thực trên CPU", "Đóng gói tf.saved_model & benchmark hiệu năng"],
        ["4", "Nguyễn Việt Tiệp", "Phối hợp chạy trọn bộ thực nghiệm 5 seed độc lập (42..46) và kiểm tra tính tái lập kết quả", "Thực nghiệm tự động hóa (src/experiments.py)"],
        ["", "Nguyễn Hoàng Nam", "Đối chiếu kết quả FactorizedTopK của TFRS với NumPy; tổng hợp bảng số liệu Baselines", "Phân tích thống kê Mean ± SD qua 5 seed"],
        ["", "Nguyễn Duy Minh", "Phân tích đường cong hội tụ Loss/Validation và hoàn thiện nội dung Chương 2 & Chương 4", "Tổng hợp biểu đồ hội tụ & công thức tối ưu"],
        ["", "Phan Hoài Nam", "Chạy Ablation Study 5 cấp độ, khảo sát d ∈ {8..128}, phân tích đuôi dài Head/Mid/Tail & Coverage", "Trích xuất biểu đồ so sánh & viết Chương 3, 5"],
        ["", "Nguyễn Ngọc Sáng", "Thực hiện chiếu giảm chiều t-SNE, truy vấn lân cận Cosine và xây dựng Notebook Demo vấn đáp", "Trực quan hóa Scikit-learn t-SNE & Case Study"],
        ["5", "Nguyễn Việt Tiệp", "Tổng hợp, biên tập và chuẩn hóa định dạng toàn bộ Báo cáo Word 6 chương; rà soát kho GitHub", "Chế bản tài liệu Word & kiểm tra quy chuẩn HaUI"],
        ["", "Nguyễn Hoàng Nam", "Kiểm tra chéo toàn bộ công thức toán học, số liệu bảng biểu và chạy lại 10/10 Unit Tests", "Đối soát chất lượng định lượng cuối cùng"],
        ["", "Nguyễn Duy Minh", "Biên soạn tài liệu hỏi – đáp bảo vệ vấn đáp (DEFENSE_QA.md) phần kiến trúc TFRS & Log-Q", "Hệ thống hóa câu hỏi phản biện chuyên môn"],
        ["", "Phan Hoài Nam", "Rà soát phần nhận xét thực nghiệm Ablation, biểu đồ độ phân giải cao và tóm tắt README.md", "Kiểm tra tính nhất quán giữa code và báo cáo"],
        ["", "Nguyễn Ngọc Sáng", "Kiểm thử lần cuối kịch bản Demo trực tiếp trên CLI & Colab, chuẩn bị nội dung trình diễn", "Chạy thử nghiệm đầu-cuối & luyện tập bảo vệ"],
        ["", "Cả nhóm (Nhóm 9)", "Họp tổng duyệt báo cáo, kiểm tra toàn bộ sản phẩm nộp và thống nhất phân công thuyết trình", "Thảo luận nhóm & nghiệm thu nội bộ"],
    ]
    add_styled_table(
        doc,
        headers=["Tuần", "Người thực hiện", "Nội dung công việc chi tiết", "Phương pháp thực hiện"],
        rows=schedule_rows,
        caption_text="Bảng 6.1: Bảng phân công nhiệm vụ và tiến độ thực hiện đề tài trong 5 tuần của Nhóm 9",
        col_widths_cm=[1.2, 3.3, 6.8, 4.2],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                    WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=9.8,
    )

    # ======================================================================
    # TÀI LIỆU THAM KHẢO
    # ======================================================================
    add_chapter(doc, "TÀI LIỆU THAM KHẢO", page_break=True)
    refs = [
        ("[1]", "Deep Neural Networks for YouTube Recommendations",
         "Paul Covington, Jay Adams, Emre Sargin - Proceedings of the 10th ACM Conference on Recommender Systems (RecSys), tr. 191–198, 2016."),
        ("[2]", "Performance of Recommender Algorithms on Top-N Recommendation Tasks",
         "Paolo Cremonesi, Yehuda Koren, Roberto Turrin - Proceedings of the 4th ACM Conference on Recommender Systems (RecSys), tr. 39–46, 2010."),
        ("[3]", "Accelerating Large-Scale Inference with Anisotropic Vector Quantization (ScaNN)",
         "Ruiqi Guo, Philip Sun, Erik Lindgren, Quan Geng, David Simcha, Felix Chern, Sanjiv Kumar - Proceedings of the 37th International Conference on Machine Learning (ICML), PMLR 119, tr. 3887–3896, 2020."),
        ("[4]", "The MovieLens Datasets: History and Context",
         "F. Maxwell Harper, Joseph A. Konstan - ACM Transactions on Interactive Intelligent Systems (TiiS), Tập 5, Số 4, Bài 19, 2015. https://grouplens.org/datasets/movielens/100k/"),
        ("[5]", "Collaborative Filtering for Implicit Feedback Datasets",
         "Yifan Hu, Yehuda Koren, Chris Volinsky - Proceedings of the 8th IEEE International Conference on Data Mining (ICDM), tr. 263–272, 2008."),
        ("[6]", "Adam: A Method for Stochastic Optimization",
         "Diederik P. Kingma, Jimmy Ba - Proceedings of the 3rd International Conference on Learning Representations (ICLR), arXiv:1412.6980, 2015."),
        ("[7]", "Matrix Factorization Techniques for Recommender Systems",
         "Yehuda Koren, Robert Bell, Chris Volinsky - IEEE Computer, Tập 42, Số 8, tr. 30–37, 2009."),
        ("[8]", "TensorFlow Recommenders: Official Documentation & Tutorials (Recommending movies: retrieval, Featurization, Deep Recommenders)",
         "Maciej Kula, James Chen et al. - Google TensorFlow Team, 2020–2026. https://www.tensorflow.org/recommenders và https://github.com/tensorflow/recommenders"),
        ("[9]", "Visualizing Data using t-SNE",
         "Laurens van der Maaten, Geoffrey Hinton - Journal of Machine Learning Research (JMLR), Tập 9, tr. 2579–2605, 2008."),
        ("[10]", "Sampling-Bias-Corrected Neural Modeling for Large Corpus Item Recommendations",
         "Xinyang Yi, Ji Yang, Lichan Hong, Derek Zhiyuan Cheng, Lukasz Heldt, Aditee Kumthekar, Zhe Zhao, Li Wei, Ed Chi (Google Research) - Proceedings of the 13th ACM Conference on Recommender Systems (RecSys), tr. 269–277, 2019."),
    ]
    for num, title, author_pub in refs:
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.12
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4.5)
        r1 = p.add_run(f"{num} {title}\n")
        set_run_font(r1, "Times New Roman", 13, bold=False)
        r2 = p.add_run(author_pub)
        set_run_font(r2, "Times New Roman", 13, bold=False)
