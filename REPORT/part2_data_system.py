"""Phần 2 Báo cáo BTL Học phần Trí tuệ nhân tạo (IT6094 - HaUI):
- CHƯƠNG 3: PHÂN TÍCH VÀ XỬ LÝ DỮ LIỆU
- CHƯƠNG 4: XÂY DỰNG HỆ THỐNG
"""
from docx.enum.text import WD_ALIGN_PARAGRAPH
import pandas as pd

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
    mhat,
    mnary,
    mr,
    msqrt,
    msub,
    msubsup,
    msup,
    mt,
)


def _top10_movies_rows(ml_dir):
    ratings = pd.read_csv(ml_dir / "u.data", sep="\t", names=["user_id", "item_id", "rating", "timestamp"])
    items = pd.read_csv(ml_dir / "u.item", sep="|", usecols=[0, 1], names=["item_id", "title"], encoding="latin-1")
    agg = (ratings.groupby("item_id")
           .agg(n_ratings=("rating", "size"), mean_rating=("rating", "mean"))
           .reset_index()
           .sort_values(["n_ratings", "mean_rating"], ascending=[False, False])
           .head(10)
           .merge(items, on="item_id"))
    rows = []
    for rk, r in enumerate(agg.itertuples(), 1):
        rows.append([
            str(rk),
            str(r.item_id),
            r.title,
            f"{r.n_ratings:,}",
            f"{r.n_ratings / 943 * 100:.1f}%",
            f"{r.mean_rating:.2f} ★",
        ])
    return rows


def build_chapter3_data(doc, fig_dir, ml_dir, eda):
    """CHƯƠNG 3: PHÂN TÍCH VÀ XỬ LÝ DỮ LIỆU."""
    add_chapter(doc, "CHƯƠNG 3: PHÂN TÍCH VÀ XỬ LÝ DỮ LIỆU", page_break=True)

    # ---------------- 3.1 ----------------
    add_h2(doc, "3.1. Khảo sát cấu trúc tệp và kiểm định chất lượng dữ liệu")
    add_para(
        doc,
        "Bộ dữ liệu MovieLens 100K sau khi tải tự động qua mô-đun src/data.py và giải nén vào thư mục "
        "data/ml-100k/ bao gồm các tệp văn bản phẳng được chuẩn hóa bởi GroupLens Research. Ba bảng thực thể – "
        "quan hệ cốt lõi phục vụ huấn luyện mô hình là u.data, u.user và u.item, đi kèm hai tệp từ điển phụ trợ "
        "u.genre và u.occupation. Đặc tả kỹ thuật chi tiết của từng tệp được trình bày tại Bảng 3.1."
    )

    add_styled_table(
        doc,
        headers=["Tên tệp", "Phân tách", "Số dòng", "Các trường thuộc tính", "Vai trò trong pipeline"],
        rows=[
            ["u.data", "Tab (\\t)", f"{eda['n_ratings']:,}", "user_id, item_id, rating (1..5), timestamp", "Bảng sự kiện tương tác trung tâm"],
            ["u.user", "Dấu |", f"{eda['n_users']:,}", "user_id, age, gender, occupation, zip_code", "Đặc trưng nhân khẩu học Tháp User"],
            ["u.item", "Dấu |", f"{eda['n_items']:,}", "item_id, title, release_date, url + 19 cột thể loại", "Danh mục ứng viên & thể loại Tháp Phim"],
            ["u.genre", "Dấu |", "19", "genre_name, genre_id (0..18)", "Ánh xạ tên 19 lớp nhãn thể loại"],
            ["u.occupation", "Dòng mới", "21", "occupation_name", "Danh mục chuẩn 21 nhóm nghề nghiệp"],
        ],
        caption_text="Bảng 3.1: Đặc tả lược đồ và định dạng các tệp dữ liệu trong gói MovieLens 100K",
        col_widths_cm=[2.3, 2.0, 1.9, 5.2, 4.1],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER,
                    WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=10.5,
    )

    add_para(
        doc,
        "Quá trình kiểm định chất lượng dữ liệu tự động (data sanity check) ghi nhận ba đặc điểm kỹ thuật rất "
        "quan trọng ảnh hưởng trực tiếp tới thiết kế tiền xử lý:"
    )
    add_bullet(
        doc,
        "Tính đầy đủ và không trùng lặp tương tác: ",
        "Tệp u.data có đúng 100.000 dòng, 0 giá trị khuyết thiếu (NaN/Null) trên cả bốn cột và 0 cặp "
        "(user_id, item_id) bị lặp lại — nghĩa là mỗi người dùng chỉ đánh giá một bộ phim tối đa một lần."
    )
    add_bullet(
        doc,
        "Xử lý bảng mã ký tự quốc tế (Encoding): ",
        "Tệp u.item chứa nhiều tựa phim tiếng Pháp, Đức, Tây Ban Nha có dấu trọng âm theo chuẩn ISO-8859-1 "
        "(latin-1). Nếu đọc bằng UTF-8 mặc định sẽ phát sinh lỗi UnicodeDecodeError; do đó hàm load_items() "
        "chỉ định tường minh encoding='latin-1'."
    )
    add_bullet(
        doc,
        "Hiện tượng trùng chuỗi tên phim trên các mã item_id khác nhau: ",
        f"Trong {eda['n_items']:,} mã phim từ 1 đến 1.682, có {eda['title_duplicates']} dòng bị trùng chuỗi "
        "title (chỉ còn 1.664 tiêu đề duy nhất nếu gộp theo tên). Vì vậy, chương trình sử dụng item_id dạng "
        "chuỗi làm khóa định danh duy nhất cho tầng StringLookup để bảo toàn trọn vẹn 1.682 thực thể phim, "
        "chỉ ánh xạ sang title ở tầng hiển thị kết quả cuối cùng."
    )

    # ---------------- 3.2 ----------------
    add_h2(doc, "3.2. Phân tích phân bố điểm đánh giá và độ thưa ma trận tương tác")
    add_para(
        doc,
        "Độ thưa (Sparsity) của ma trận tương tác R kích thước |U| × |I| đo lường tỉ lệ các cặp người dùng – "
        "phim chưa từng có tương tác trong lịch sử, được xác định theo công thức:"
    )
    add_omml_equation(
        doc,
        mt("Sparsity") + mt(" = 1 − ") + mfrac(
            mdelim(mr("D"), "|", "|"),
            mdelim(mr("U"), "|", "|") + mt(" × ") + mdelim(mr("I"), "|", "|"),
        ) + mt(" = 1 − ") + mfrac(mt("100.000"), mt("943 × 1.682")) + mt(" ≈ 93,70%"),
        "3.1",
    )

    rc = eda["rating_counts"]
    add_styled_table(
        doc,
        headers=["Chỉ số thống kê khám phá", "Giá trị đo được", "Ý nghĩa đối với bài toán học sâu truy xuất"],
        rows=[
            ["Kích thước không gian (|U| × |I|)", "943 × 1.682 = 1.586.126 ô", "Mỗi người dùng cần sàng lọc từ 1.682 ứng viên"],
            ["Mật độ tương tác / Độ thưa", f"{eda['density']*100:.2f}% / {eda['sparsity']*100:.2f}%", "Cực thưa -> bắt buộc nén sang không gian nhúng d chiều"],
            ["Điểm đánh giá trung bình ± SD", f"{eda['rating_mean']:.3f} ± {eda['rating_std']:.3f} sao", "Thiên lệch dương rõ rệt về vùng điểm khen (3–5 sao)"],
            ["Lượt đánh giá / người dùng (Min / Trung vị / Max)",
             f"{eda['per_user_min']} / {eda['per_user_median']:.0f} / {eda['per_user_max']}",
             "Mọi user đều có ≥ 20 tương tác để học vector cá nhân"],
            ["Lượt đánh giá / bộ phim (Min / Trung vị / Max)",
             f"{eda['per_item_min']} / {eda['per_item_median']:.0f} / {eda['per_item_max']}",
             f"{eda['items_with_1_rating']} phim chỉ có 1 lượt; {eda['items_with_lt5_ratings']} phim < 5 lượt"],
            ["Tỉ trọng của 20% phim đầu bảng", f"{eda['top20pct_items_share_of_ratings']*100:.2f}% tổng lượt xem",
             "Quy luật Pareto mạnh -> gây thiên lệch In-Batch Softmax"],
        ],
        caption_text="Bảng 3.2: Bảng tổng hợp các chỉ số thống kê mô tả của bộ dữ liệu MovieLens 100K",
        col_widths_cm=[4.8, 4.1, 6.6],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=10.5,
    )

    add_para(
        doc,
        f"Biểu đồ phân bố tần suất 5 mức điểm sao trên Hình 3.1 cho thấy dữ liệu tập trung mạnh ở vùng đánh "
        f"giá tích cực: mức 4 sao dẫn đầu với {rc['4']:,} lượt (34,17%), tiếp theo là 3 sao ({rc['3']:,} lượt "
        f"– 27,15%) và 5 sao ({rc['5']:,} lượt – 21,20%), trong khi mức 2 sao ({rc['2']:,} lượt – 11,37%) và 1 "
        f"sao ({rc['1']:,} lượt – 6,11%) chiếm tỉ lệ nhỏ. Tổng cộng hơn 82,5% tương tác đạt từ 3 sao trở lên, "
        "khẳng định hành vi một người dùng chọn xem một bộ phim đã hàm chứa xác suất quan tâm cao, hoàn toàn "
        "phù hợp để huấn luyện tác vụ Truy xuất (Retrieval) theo chuẩn TFRS."
    )

    add_figure(
        doc,
        fig_dir / "eda_rating_distribution.png",
        "Hình 3.1: Biểu đồ phân bố số lượng lượt đánh giá theo từng mức điểm từ 1 đến 5 sao",
        width_cm=10.8,
    )

    # ---------------- 3.3 ----------------
    add_h2(doc, "3.3. Phân tích hành vi người dùng và hiệu ứng đuôi dài (Long-Tail) của phim")
    add_para(
        doc,
        "Quan sát phân bố mức độ hoạt động của 943 người dùng trên Hình 3.2 (trục hoành thang logarit), số "
        "lượng đánh giá mỗi người trải dài từ tối thiểu 20 phim đến tối đa 737 phim, với giá trị trung vị là "
        "65 phim và trung bình là 106,04 phim. Khoảng cách lớn giữa trung bình và trung vị phản ánh sự tồn tại "
        "của một nhóm nhỏ những người xem phim rất tích cực (power users) đóng góp hàng trăm đánh giá, bên cạnh "
        "đa số người dùng thông thường xem từ 20 đến 80 phim."
    )

    add_figure(
        doc,
        fig_dir / "eda_ratings_per_user.png",
        "Hình 3.2: Biểu đồ histogram phân bố số lượt đánh giá trên mỗi người dùng (thang logarit)",
        width_cm=10.8,
    )

    add_para(
        doc,
        "Ở chiều ngược lại, phân bố độ phổ biến của 1.682 bộ phim trên Hình 3.3 và danh sách 10 bộ phim nhiều "
        "lượt đánh giá nhất tại Bảng 3.3 bộc lộ quy luật đuôi dài (Long-Tail / Power-law) cực kỳ rõ nét. Trên "
        "đồ thị log-log (Hình 3.3), nhóm khoảng 300 phim đầu bảng giữ tần suất rất cao (từ trên 100 đến 583 "
        f"lượt), chiếm tới {eda['top20pct_items_share_of_ratings']*100:.2f}% toàn bộ dữ liệu; sau điểm gãy, "
        f"đường cong dốc đứng xuống vùng đuôi dài gồm {eda['items_with_lt5_ratings']} bộ phim có dưới 5 đánh "
        f"giá (trong đó {eda['items_with_1_rating']} phim chỉ xuất hiện đúng 1 lần)."
    )

    add_figure(
        doc,
        fig_dir / "eda_item_popularity.png",
        "Hình 3.3: Đường cong phân bố đuôi dài (Long-Tail) của độ phổ biến phim trên hệ trục log-log",
        width_cm=10.8,
    )

    add_styled_table(
        doc,
        headers=["Hạng", "Mã phim", "Tên bộ phim (Năm phát hành)", "Số lượt đánh giá", "% Khán giả đã xem", "Điểm TB"],
        rows=_top10_movies_rows(ml_dir),
        caption_text="Bảng 3.3: Danh sách Top-10 bộ phim có số lượt đánh giá cao nhất trong MovieLens 100K",
        col_widths_cm=[1.2, 1.7, 5.8, 2.4, 2.4, 2.0],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                    WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER],
        font_pt=10.3,
    )

    add_para(
        doc,
        "Phát hiện từ Bảng 3.3 và Hình 3.3 có ý nghĩa quyết định tới thiết kế hàm mất mát ở Chương 4: bộ phim "
        "Star Wars (1977) xuất hiện với tần suất 583 / 100.000, lớn gấp 583 lần một bộ phim ở vùng đuôi dài! "
        "Khi lấy mẫu ngẫu nhiên một lô B = 2.048 tương tác, Star Wars xuất hiện trung bình ~12 lần trong mỗi "
        "lô để làm mẫu âm cho các người dùng khác. Nếu không hiệu chỉnh xác suất lấy mẫu Log-Q, mô hình sẽ liên "
        "tục trừ gradient của các phim phổ biến này, gây sụp đổ độ chính xác sau vài epoch."
    )

    # ---------------- 3.4 ----------------
    add_h2(doc, "3.4. Phân tích đặc trưng nội dung thể loại và nhân khẩu học người dùng")
    add_para(
        doc,
        "Khảo sát 19 nhãn thể loại điện ảnh trên Hình 3.4 cho thấy sự mất cân bằng tự nhiên giữa các dòng phim: "
        "Drama (725 phim) và Comedy (505 phim) là hai nhãn phổ quát xuất hiện trong phần lớn tác phẩm, kế tiếp "
        "là Action và Thriller (cùng 251 phim), Romance (247 phim), Adventure (135 phim), Children's (122 phim), "
        "Crime (109 phim) và Sci-Fi (101 phim). Trung bình mỗi bộ phim mang 1,72 nhãn thể loại, do đó việc mã "
        "hóa thành vector nhị phân đa nhãn (multi-hot vector 19 chiều) rồi chiếu qua tầng ẩn Dense(ReLU) cho "
        "phép Tháp phim chia sẻ tri thức hiệu quả từ các phim phổ biến sang các phim hiếm có cùng tổ hợp thể loại."
    )

    add_figure(
        doc,
        fig_dir / "eda_genres.png",
        "Hình 3.4: Biểu đồ số lượng bộ phim theo từng nhãn trong 19 thể loại của MovieLens 100K",
        width_cm=12.4,
    )

    add_para(
        doc,
        f"Về phía người dùng (Hình 3.5), độ tuổi dao động từ {eda['age_min']} đến {eda['age_max']} tuổi (trung "
        f"bình {eda['age_mean']:.1f} tuổi), tập trung đông nhất trong độ tuổi sinh viên và người đi làm trẻ từ "
        f"20 đến 35 tuổi. Cơ cấu giới tính gồm {eda['gender_counts']['M']} nam (71,05%) và "
        f"{eda['gender_counts']['F']} nữ (28,95%). Trong 21 nhóm nghề nghiệp, sinh viên (student: 196 người) "
        "chiếm tỉ lệ cao nhất, tiếp theo là nhóm khác (105), nhà giáo dục (95), quản trị viên (79), kỹ sư (67) "
        "và lập trình viên (66). Ngoài ra, phân bố thời gian thu thập dữ liệu theo từng tháng trên Hình 3.6 "
        "xác nhận dữ liệu trải liên tục trong 7 tháng từ 09/1997 đến 04/1998, đạt đỉnh vào tháng 11/1997."
    )

    add_figure(
        doc,
        fig_dir / "eda_demographics.png",
        "Hình 3.5: Phân bố đặc trưng nhân khẩu học của 943 người dùng (Độ tuổi, Giới tính, Nghề nghiệp)",
        width_cm=14.2,
    )

    add_figure(
        doc,
        fig_dir / "eda_ratings_over_time.png",
        "Hình 3.6: Biểu đồ số lượng lượt đánh giá thu thập theo từng tháng (09/1997 – 04/1998)",
        width_cm=11.2,
    )

    # ---------------- 3.5 ----------------
    add_h2(doc, "3.5. Tiền xử lý đặc trưng, phân chia Train / Validation / Test và luồng tf.data")
    add_para(
        doc,
        "Toàn bộ quy trình tiền xử lý dữ liệu và đóng gói tensor trong src/data.py được thiết kế theo luồng "
        "5 bước khép kín minh họa tại Hình 3.7 nhằm đảm bảo tính tái lập tuyệt đối và không rò rỉ dữ liệu:"
    )

    add_figure(
        doc,
        fig_dir / "fig_ch3_data_pipeline.png",
        "Hình 3.7: Lưu đồ quy trình chuẩn hóa đặc trưng, chia tập 72/8/20 và đóng gói luồng dữ liệu tf.data.Dataset",
        width_cm=14.0,
    )

    add_bullet(
        doc,
        "Chuẩn hóa định danh và rời rạc hóa độ tuổi: ",
        "Các trường định danh user_id, item_id, gender, occupation được ép sang kiểu chuỗi ký tự thống nhất. "
        "Biến tuổi liên tục được rời rạc hóa qua hàm np.digitize theo 6 ngưỡng ranh giới chuẩn của GroupLens "
        "[18, 25, 35, 45, 50, 56] thành 7 nhóm tuổi (age_bucket ∈ {'0', ..., '6'}) giúp mô hình học quan hệ phi "
        "tuyến theo lứa tuổi (ví dụ nhóm thiếu nhi < 18 tuổi ưu tiên phim hoạt hình so với nhóm 25–35 tuổi)."
    )
    add_bullet(
        doc,
        "Phân chia Train / Validation / Test độc lập (72% / 8% / 20%): ",
        "Từ 100.000 tương tác đã hoán vị ngẫu nhiên theo hạt giống seed, hệ thống tách cố định 20% (20.000 mẫu) "
        "làm tập Test độc lập hoàn toàn (khớp tỉ lệ 80/20 trong tutorial TFRS). Từ 80.000 mẫu còn lại, hệ thống "
        "trích 10% (8.000 mẫu) làm tập Validation để theo dõi EarlyStopping sau mỗi epoch và dùng 72.000 mẫu "
        "còn lại làm tập Train. Tần suất phim q(v) chỉ được tính trên 72.000 mẫu Train này."
    )
    add_bullet(
        doc,
        "Tối ưu hiệu năng I/O với tf.data.Dataset: ",
        "Dữ liệu Train được nạp vào bộ nhớ đệm qua .cache(), xáo trộn lại mỗi chu kỳ học (.shuffle(72000, "
        "reshuffle_each_iteration=True)), chia lô batch_size = 2.048 và nạp trước bất đồng bộ (.prefetch(AUTOTUNE)); "
        "hai tập Validation và Test được gom lô batch_size = 4.096 và cache cố định để tăng tốc đánh giá."
    )


def build_chapter4_system(doc, fig_dir, results):
    """CHƯƠNG 4: XÂY DỰNG HỆ THỐNG."""
    add_chapter(doc, "CHƯƠNG 4: XÂY DỰNG HỆ THỐNG", page_break=True)

    # ---------------- 4.1 ----------------
    add_h2(doc, "4.1. Phân tích thiết kế ứng dụng và kiến trúc mô-đun phần mềm")
    add_para(
        doc,
        "Hệ thống phần mềm Nhóm 9 xây dựng hướng tới hai nhóm đối tượng sử dụng như mô tả trên Biểu đồ Use Case "
        "tại Hình 4.1 và đặc tả tại Bảng 4.1: Kỹ sư AI / Người vận hành (thực hiện tải dữ liệu, phân tích EDA, "
        "huấn luyện, thực nghiệm đa seed và xuất chỉ mục) và Người dùng cuối (nhận danh sách Top-K phim gợi ý "
        "cá nhân hóa thông qua CLI hoặc Notebook Demo)."
    )

    add_figure(
        doc,
        fig_dir / "diag_use_case.png",
        "Hình 4.1: Biểu đồ ca sử dụng (Use Case Diagram) của hệ thống gợi ý phim Nhóm 9",
        width_cm=13.6,
    )

    add_styled_table(
        doc,
        headers=["Mã UC", "Tên ca sử dụng", "Tác nhân chính", "Mô tả luồng xử lý và kết quả đầu ra"],
        rows=[
            ["UC01", "Tải & kiểm định dữ liệu", "Kỹ sư AI", "Tải ml-100k.zip từ GroupLens (nếu thiếu), giải nén và kiểm tra kích thước 100.000 × 943 × 1.682."],
            ["UC02", "Phân tích khám phá (EDA)", "Kỹ sư AI", "Trích xuất chỉ số thống kê ra eda_stats.json và kết xuất bộ biểu đồ EDA độ phân giải cao."],
            ["UC03", "Huấn luyện mô hình gợi ý", "Kỹ sư AI", "Huấn luyện Baselines hoặc Two-Tower TFRS (có/không Log-Q, đặc trưng phụ) kèm dừng sớm."],
            ["UC04", "Đánh giá đa độ đo", "Kỹ sư AI / Người dùng", "Đo FactorizedTopK toàn kho (K=1..100) và HitRate, Precision, Recall, NDCG@K đã lọc phim đã xem."],
            ["UC05", "Xuất chỉ mục SavedModel", "Kỹ sư AI", "Đóng gói Tháp User cùng 1.682 vector phim vào tầng BruteForce và lưu chuẩn tf.saved_model."],
            ["UC06", "Truy vấn gợi ý Top-K phim", "Người dùng xem phim", "Nhập mã user_id (1..943), đối chiếu phim yêu thích và trả về Top-K phim gợi ý dưới 1 ms."],
        ],
        caption_text="Bảng 4.1: Đặc tả các ca sử dụng chính của hệ thống gợi ý phim trên TFRS",
        col_widths_cm=[1.5, 3.6, 2.7, 7.7],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=10.3,
    )

    add_para(
        doc,
        "Về tổ chức mã nguồn, hệ thống tuân thủ nguyên tắc tách biệt trách nhiệm (Separation of Concerns) như "
        "thể hiện tại Hình 4.2: tệp điều phối dòng lệnh main.py gọi xuống gói src/ gồm các mô-đun độc lập "
        "(config.py, data.py, models.py, engine.py, eda.py, experiments.py, report_figures.py, utils.py) và "
        "được kiểm chứng bởi gói kiểm thử đơn vị tests/test_pipeline.py."
    )

    add_figure(
        doc,
        fig_dir / "diag_module_class.png",
        "Hình 4.2: Kiến trúc phân tầng mô-đun và lớp phần mềm trong cây thư mục dự án",
        width_cm=14.0,
    )

    # ---------------- 4.2 ----------------
    add_h2(doc, "4.2. Xây dựng các mô hình cơ sở (Baselines) và Two-Tower gốc")
    add_para(
        doc,
        "Để thiết lập hệ quy chiếu khách quan đánh giá hiệu quả của kiến trúc đề xuất, nhóm cài đặt ba mô hình "
        "đối chứng trong src/models.py và src/experiments.py:"
    )
    add_bullet(
        doc,
        "Mô hình Ngẫu nhiên (RandomBaseline – 0 tham số học): ",
        "Sinh ma trận điểm ngẫu nhiên xác định theo hạt giống seed kích thước 943 × 1.682, đóng vai trò mốc sàn "
        "kiểm định lý thuyết K / 1.682 cho toàn bộ pipeline tính độ đo."
    )
    add_bullet(
        doc,
        "Mô hình Độ phổ biến (PopularityBaseline – 0 tham số học): ",
        "Thống kê số lượt xuất hiện của từng bộ phim trên tập Train và gợi ý các phim đông khán giả nhất cho "
        "mọi người dùng. Khi hai phim bằng lượt xem, mô hình trừ đi một lượng tất định cực nhỏ 10^{-9} × chỉ_số "
        "để đảm bảo thứ tự sắp xếp duy nhất, ổn định 100% giữa các lần chạy."
    )
    add_bullet(
        doc,
        "Mô hình Two-Tower gốc của TFRS (Vanilla Two-Tower – 84.064 tham số): ",
        "Cài đặt đúng theo cấu hình hướng dẫn basic_retrieval của TensorFlow Recommenders: sử dụng hai tầng "
        "StringLookup + Embedding(d = 32), bộ tối ưu Adagrad(lr = 0,1), kích thước lô batch_size = 8.192 và hàm "
        "mất mát tfrs.tasks.Retrieval mặc định chưa bật hiệu chỉnh Log-Q hay loại bỏ Accidental Hits."
    )

    # ---------------- 4.3 ----------------
    add_h2(doc, "4.3. Xây dựng kiến trúc mô hình Two-Tower Retrieval đề xuất")
    add_para(
        doc,
        "Trên cơ sở khắc phục hạn chế của mô hình TFRS gốc, nhóm thiết kế kiến trúc Two-Tower đề xuất với hai "
        "chế độ vận hành linh hoạt thông qua cờ cấu hình use_features trong hàm build_towers() (src/models.py):"
    )
    add_bullet(
        doc,
        "Phiên bản 1 – Two-Tower đề xuất Chỉ-ID (use_features = False): ",
        "Tháp người dùng UserTower gồm tầng StringLookup(vocab=943) nối tiếp tầng Embedding(944, 32) có gắn "
        "điều chuẩn L2; Tháp phim ItemTower gồm tầng StringLookup(vocab=1.682) nối tiếp tầng Embedding(1.683, "
        "32) có điều chuẩn L2. Phiên bản này giữ cấu trúc siêu gọn nhẹ, tương thích trực tiếp với việc xuất chỉ "
        "mục BruteForce SavedModel chỉ nhận đầu vào là một chuỗi user_id duy nhất."
    )
    add_bullet(
        doc,
        "Phiên bản 2 – Two-Tower mở rộng Đa đặc trưng (use_features = True): ",
        "Tháp người dùng nhúng đồng thời user_id (32 chiều), occupation (22 × 8 chiều), gender (3 × 8 chiều) "
        "và age_bucket (8 × 8 chiều), ghép nối thành vector 56 chiều rồi chiếu tuyến tính qua tầng Dense(32). "
        "Tháp phim nhúng item_id (32 chiều), đưa vector nhị phân 19 thể loại qua tầng ẩn phi tuyến Dense(16, "
        "activation='relu'), ghép nối thành vector 48 chiều rồi chiếu tuyến tính qua tầng Dense(32) về không "
        "gian chung R^32."
    )

    add_para(
        doc,
        "Công thức toán học tổng quát để tính chính xác số lượng tham số khả vi (Trainable Parameters) tại một "
        "tầng nhúng Embedding (với từ điển |V| phần tử cộng 1 vị trí dự phòng OOV) và tại một tầng kết nối đầy "
        "đủ Dense (có hệ số độ lệch bias) lần lượt là:"
    )
    add_omml_equation(
        doc,
        msub(mt("Params"), mt("Embedding")) + mt(" = ") + mdelim(mdelim(mr("V"), "|", "|") + mt(" + 1")) + mt(" × ") + mr("d"),
        "4.1",
    )
    add_omml_equation(
        doc,
        msub(mt("Params"), mt("Dense")) + mt(" = ") + mdelim(msub(mr("N"), mt("in")) + mt(" + 1")) + mt(" × ") + msub(mr("N"), mt("out")),
        "4.2",
    )

    n_id = results["two_tower_id"]["summary"]["n_params"]
    n_ft = results["two_tower_features"]["summary"]["n_params"]
    add_styled_table(
        doc,
        headers=["Nhánh / Tên lớp (Layer)", "Cấu hình & Siêu tham số", "Output Shape", "Params (Chỉ-ID)", "Params (Đa đặc trưng)"],
        rows=[
            ["User: id_lookup (StringLookup)", "Vocab = 943 user_id (+1 OOV)", "[B]", "0", "0"],
            ["User: id_emb (Embedding)", "Input = 944, Dim = 32, L2 = 1e-6", "[B, 32]", "30,208", "30,208"],
            ["User: occ_emb (Embedding)", "Vocab = 21 (+1 OOV), Dim = 8", "[B, 8]", "—", "176"],
            ["User: gen_emb (Embedding)", "Vocab = 2 (+1 OOV), Dim = 8", "[B, 8]", "—", "24"],
            ["User: age_emb (Embedding)", "Vocab = 7 (+1 OOV), Dim = 8", "[B, 8]", "—", "64"],
            ["User: concat + proj (Dense)", "Concat(32+8+8+8=56) → Dense(32)", "[B, 32]", "—", "1,824"],
            ["Movie: id_lookup (StringLookup)", "Vocab = 1.682 item_id (+1 OOV)", "[B]", "0", "0"],
            ["Movie: id_emb (Embedding)", "Input = 1.683, Dim = 32, L2 = 1e-6", "[B, 32]", "53,856", "53,856"],
            ["Movie: genre_dense (Dense+ReLU)", "Input = 19 thể loại → Dense(16, ReLU)", "[B, 16]", "—", "320"],
            ["Movie: concat + proj (Dense)", "Concat(32+16=48) → Dense(32, Linear)", "[B, 32]", "—", "1,568"],
            ["Interaction: Dot Product", "S = U · V^T (kèm Log-Q khi train)", "[B, B]", "0", "0"],
            ["**Tổng số tham số (Total Params)**", "**Gọn nhẹ < 0,1 triệu tham số**", "**—**", f"**{n_id:,}**", f"**{n_ft:,}**"],
        ],
        caption_text="Bảng 4.2: Chi tiết kiến trúc từng tầng mạng, kích thước Tensor và số lượng tham số của hai mô hình Two-Tower",
        col_widths_cm=[4.2, 4.4, 2.2, 2.3, 2.4],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
                    WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT],
        font_pt=9.8,
    )

    add_para(
        doc,
        f"Như thể hiện tường minh tại Bảng 4.2, mô hình Two-Tower Chỉ-ID chỉ sử dụng đúng {n_id:,} tham số "
        f"(≈ 328 KB bộ nhớ float32), và ngay cả khi bổ sung trọn bộ 4 nguồn đặc trưng phụ cùng các tầng chiếu "
        f"Dense, tổng số tham số của bản Đa đặc trưng cũng chỉ tăng thêm 3.976 tham số (đạt {n_ft:,} tham số, "
        "tăng chưa đầy 4,8%). Kiến trúc siêu gọn này giúp mô hình huấn luyện hoàn tất trên CPU chỉ trong ~10 "
        "giây và đạt tốc độ suy luận dưới 1 mili-giây."
    )

    # ---------------- 4.4 ----------------
    add_h2(doc, "4.4. Kỹ thuật tối ưu hóa mô hình")
    add_para(
        doc,
        "Để mạng Hai tháp vượt qua bẫy thiên lệch phổ biến của dữ liệu đuôi dài và hội tụ ổn định mà không bị "
        "quá khớp, nhóm áp dụng kết hợp bốn kỹ thuật tối ưu và điều chuẩn trọng yếu dưới đây."
    )

    add_h3(doc, "4.4.1. Hàm mất mát In-Batch Softmax và hiệu chỉnh thiên lệch lấy mẫu Log-Q")
    add_para(
        doc,
        "Gọi q(v_n) = max(count_train(v_n) / |D_train|, q_min) là xác suất thực nghiệm một bộ phim v_n xuất "
        "hiện làm mẫu ứng viên trong lô huấn luyện (ước lượng bởi hàm item_sampling_probs trên tập Train). Thay "
        "vì đưa trực tiếp tích vô hướng s_{m,n} = <u_m, v_n> vào hàm Softmax gây phạt quá mức các bộ phim ăn "
        "khách có q(v_n) lớn, mô hình áp dụng phép hiệu chỉnh Log-Q (Yi et al., 2019) thông qua tham số "
        "candidate_sampling_probability của tfrs.tasks.Retrieval:"
    )
    add_omml_equation(
        doc,
        msubsup(mr("s"), mr("m,n"), mt("c")) + mt(" = ")
        + mdelim(msub(mr("u"), mr("m")) + mt(", ") + msub(mr("v"), mr("n")), "⟨", "⟩")
        + mt(" − log ") + mr("q") + mdelim(msub(mr("v"), mr("n"))),
        "4.3",
    )
    add_para(
        doc,
        "Nhờ trừ đi thành phần log q(v_n) trong quá trình tính mất mát huấn luyện, nghiệm tối ưu của tích vô "
        "hướng gốc <u_m, v_n> hội tụ không chệch về log P(v_n | u_m) (sai khác hằng số theo người dùng u_m), "
        "giúp thứ tự xếp hạng khi suy luận phản ánh trung thực xác suất quan tâm thực sự của khán giả."
    )

    add_h3(doc, "4.4.2. Kỹ thuật loại bỏ va chạm âm giả (Accidental Hits Removal)")
    add_para(
        doc,
        "Với kích thước lô B = 2.048 lớn hơn số lượng phim của kho (1.682 phim), trong mỗi lô luôn tồn tại các "
        "cặp chỉ số m ≠ n cùng trỏ tới một mã phim id(v_n) = id(v_m). Nhóm bật cờ remove_accidental_hits=True "
        "và truyền tensor chỉ số candidate_ids vào đối tượng self.loss_task để loại trừ các phần tử trùng mã "
        "phim khỏi mẫu số Softmax trên từng hàng m:"
    )
    add_omml_equation(
        doc,
        msub(mr("L"), mt("LogQ")) + mdelim(mr("θ")) + mt(" = −")
        + mnary("∑", mr("m") + mt("=1"), mr("B"),
                mt("log ") + mfrac(
                    mt("exp") + mdelim(msubsup(mr("s"), mr("m,m"), mt("c"))),
                    mt("exp") + mdelim(msubsup(mr("s"), mr("m,m"), mt("c"))) + mt(" + ")
                    + mnary("∑", mr("n") + mt("≠") + mr("m, ") + msub(mr("v"), mr("n")) + mt("≠") + msub(mr("v"), mr("m")), "",
                            mt("exp") + mdelim(msubsup(mr("s"), mr("m,n"), mt("c")))),
                )),
        "4.4",
    )

    add_h3(doc, "4.4.3. Thuật toán tối ưu hóa Adam")
    add_para(
        doc,
        "Thay vì dùng Adagrad với tốc độ học lớn (0,1) làm bước cập nhật đầu tiên vọt lố trên các phim phổ biến "
        "nhưng lại tắt dần quá nhanh đối với các phim ít xuất hiện, nhóm sử dụng thuật toán tối ưu thích nghi "
        "Adam (Adaptive Moment Estimation) với tốc độ học η = 2 × 10^{-3}. Tại bước cập nhật thứ t, với vector "
        "đạo hàm g_t = ∇_θ L_t, Adam duy trì đồng thời trung bình động mũ bậc nhất m_t (động lượng Momentum) "
        "và trung bình động mũ bậc hai v_t (phương sai gradient theo từng tọa độ tham số):"
    )
    add_omml_equation(
        doc,
        msub(mr("m"), mr("t")) + mt(" = ") + msub(mr("β"), mt("1")) + msub(mr("m"), mr("t−1"))
        + mt(" + ") + mdelim(mt("1 − ") + msub(mr("β"), mt("1"))) + msub(mr("g"), mr("t"))
        + mt(",      ")
        + msub(mr("v"), mr("t")) + mt(" = ") + msub(mr("β"), mt("2")) + msub(mr("v"), mr("t−1"))
        + mt(" + ") + mdelim(mt("1 − ") + msub(mr("β"), mt("2"))) + msubsup(mr("g"), mr("t"), mt("2")),
        "4.5",
    )
    add_para(
        doc,
        "Do m_0 = 0 và v_0 = 0 nên ở các bước đầu hai ước lượng bị chệch về 0; Adam thực hiện hiệu chỉnh chệch "
        "(bias correction) trước khi cập nhật bộ tham số θ_t (với β_1 = 0,9; β_2 = 0,999; ε = 10^{-7}):"
    )
    add_omml_equation(
        doc,
        msub(mhat(mr("m")), mr("t")) + mt(" = ") + mfrac(msub(mr("m"), mr("t")), mt("1 − ") + msubsup(mr("β"), mt("1"), mr("t")))
        + mt(",      ")
        + msub(mhat(mr("v")), mr("t")) + mt(" = ") + mfrac(msub(mr("v"), mr("t")), mt("1 − ") + msubsup(mr("β"), mt("2"), mr("t")))
        + mt(",      ")
        + msub(mr("θ"), mr("t+1")) + mt(" = ") + msub(mr("θ"), mr("t")) + mt(" − ")
        + mfrac(mr("η"), msqrt(msub(mhat(mr("v")), mr("t"))) + mt(" + ") + mr("ε")) + msub(mhat(mr("m")), mr("t")),
        "4.6",
    )

    add_h3(doc, "4.4.4. Các kỹ thuật điều chuẩn chống quá khớp: L2 Regularization và EarlyStopping")
    add_para(
        doc,
        "Do các ma trận nhúng ID có số lượng tham số tỉ lệ với số thực thể, nếu huấn luyện quá lâu các vector "
        "nhúng sẽ phóng đại chuẩn độ dài ||u||_2, ||v||_2 để học thuộc lòng nhiễu của tập Train. Nhóm kết hợp "
        "hai lớp bảo vệ điều chuẩn:"
    )
    add_bullet(
        doc,
        "Điều chuẩn trọng số L2 (Frobenius Weight Decay): ",
        "Gắn bộ điều chuẩn tf.keras.regularizers.l2(λ = 10^{-6}) trực tiếp lên hai bảng nhúng E_U và E_I, cộng "
        "thành phần phạt bình phương chuẩn Frobenius vào hàm mất mát tổng quát (Công thức 4.7) để giữ biên độ "
        "các tọa độ nhúng phân bố hài hòa:"
    )
    add_omml_equation(
        doc,
        msub(mr("L"), mt("total")) + mdelim(mr("θ")) + mt(" = ") + msub(mr("L"), mt("LogQ")) + mdelim(mr("θ"))
        + mt(" + ") + mr("λ") + mdelim(msubsup(mdelim(msub(mr("E"), mr("U")), "‖", "‖"), mt("F"), mt("2"))
                                       + mt(" + ")
                                       + msubsup(mdelim(msub(mr("E"), mr("I")), "‖", "‖"), mt("F"), mt("2"))),
        "4.7",
    )
    add_bullet(
        doc,
        "Dừng sớm theo độ đo mục tiêu (Validation EarlyStopping): ",
        "Sử dụng callback EarlyStopping giám sát trực tiếp chỉ số val_factorized_top_k/top_10_categorical_accuracy "
        "ở chế độ mode='max' với độ kiên nhẫn patience = 5 chu kỳ và restore_best_weights = True. Ngay khi độ "
        "chính xác trên tập Validation không tạo đỉnh mới sau 5 epoch liên tiếp, quá trình huấn luyện tự động "
        "dừng lại và khôi phục chính xác bộ trọng số tại epoch đạt cực đại."
    )

    # ---------------- 4.5 ----------------
    add_h2(doc, "4.5. Quy trình huấn luyện, lưu trữ và suy luận thời gian thực")
    add_para(
        doc,
        "Toàn bộ vòng đời vận hành của hệ thống từ khâu khởi tạo hạt giống, huấn luyện lặp hai pha Train – "
        "Validation, đánh giá độc lập trên tập Test cho tới xuất chỉ mục phục vụ trực tuyến được tổng hợp trên "
        "lưu đồ Hình 4.3."
    )

    add_figure(
        doc,
        fig_dir / "fig_ch4_system_flowchart.png",
        "Hình 4.3: Lưu đồ quy trình huấn luyện có giám sát Validation, đánh giá Test và đóng gói BruteForce SavedModel",
        width_cm=14.0,
    )

    add_para(
        doc,
        "Một tối ưu kỹ thuật quan trọng trong compute_loss() của nhóm là tắt việc tính FactorizedTopK toàn kho "
        "trong pha cập nhật gradient (compute_metrics = False khi training = True) và chỉ kích hoạt self.task "
        "trong pha Validation và Test. Thiết kế này cắt giảm hơn 70% thời gian mỗi epoch mà không làm thay đổi "
        "bất kỳ giá trị đạo hàm nào. Sau khi khôi phục trọng số tốt nhất, trọng số mạng được lưu ra tệp "
        "two_tower.weights.h5, đồng thời tầng tfrs.layers.factorized_top_k.BruteForce(model.user_model, k=10) "
        "được nạp sẵn toàn bộ 1.682 vector phim và xuất thành gói độc lập outputs/checkpoints/two_tower_index/ "
        "theo chuẩn tf.saved_model để phục vụ lệnh CLI recommend và Notebook Demo mà không cần huấn luyện lại."
    )
