"""Xây dựng 2 Trang bìa, Lời nói đầu, Mục lục và Chương 1 (Cơ sở lý thuyết)
cho Báo cáo Bài tập lớn Học phần Trí tuệ nhân tạo (IT6094) - Nhóm 9 (HaUI)."""
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Cm, Pt, RGBColor

from REPORT.docx_helpers import (
    BLACK,
    DARK_BLUE,
    add_bullet,
    add_chapter,
    add_equation,
    add_figure,
    add_h2,
    add_h3,
    add_para,
    add_styled_table,
    add_toc_field,
    set_run_font,
    start_content_section,
)

MEMBERS = [
    ("1", "2024603076", "Nguyễn Việt Tiệp", "Nhóm trưởng – Kiến trúc dự án, Pipeline dữ liệu & EDA"),
    ("2", "2024604192", "Nguyễn Hoàng Nam", "Mô hình cơ sở (Baselines), Độ đo NumPy & Unit Tests"),
    ("3", "2024603783", "Nguyễn Duy Minh", "Mô hình Two-Tower Retrieval TFRS & Hiệu chỉnh Log-Q"),
    ("4", "2024603476", "Phan Hoài Nam", "Tích hợp Side Features, Ablation Study & Đánh giá đa độ đo"),
    ("5", "2024603109", "Nguyễn Ngọc Sáng", "Chỉ mục BruteForce SavedModel, CLI/Demo & Phân tích t-SNE"),
]


def _center_line(doc, text, size_pt=13, bold=False, italic=False, space_before=0, space_after=4, color=BLACK):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", size_pt, bold=bold, italic=italic, color=color)
    return p


def build_cover_pages(doc, logo_path):
    """Tạo 2 trang bìa (Bìa chính + Bìa phụ) theo đúng mẫu Bài tập lớn HaUI."""
    # ---------------- TRANG BÌA 1 (BÌA CHÍNH) ----------------
    _center_line(doc, "TRƯỜNG ĐẠI HỌC CÔNG NGHIỆP HÀ NỘI", 14, bold=True, space_before=4, space_after=2)
    _center_line(doc, "TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG", 13, bold=True, space_after=4)
    _center_line(doc, "────────────────────────────────────", 11, bold=False, space_after=12, color=DARK_BLUE)

    p_logo = doc.add_paragraph(style="Normal")
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.first_line_indent = Cm(0)
    p_logo.paragraph_format.space_before = Pt(4)
    p_logo.paragraph_format.space_after = Pt(14)
    p_logo.add_run().add_picture(str(logo_path), width=Cm(3.6))

    _center_line(doc, "BÁO CÁO BÀI TẬP LỚN", 20, bold=True, space_before=6, space_after=4, color=DARK_BLUE)
    _center_line(doc, "HỌC PHẦN: TRÍ TUỆ NHÂN TẠO (IT6094)", 14, bold=True, space_after=18)

    _center_line(doc, "TÊN ĐỀ TÀI:", 13, bold=True, space_after=4)
    _center_line(doc, "HỆ THỐNG GỢI Ý PHIM", 18, bold=True, space_after=6, color=DARK_BLUE)
    _center_line(
        doc,
        "PHÁT TRIỂN MÔ HÌNH GỢI Ý PHIM BẰNG VECTOR NHÚNG (EMBEDDING)\n"
        "NGƯỜI DÙNG VÀ PHIM TRÊN THƯ VIỆN TENSORFLOW RECOMMENDERS",
        12.5, bold=True, space_after=20,
    )

    # Bảng thông tin căn gọn ở giữa trang bìa
    info_tbl = doc.add_table(rows=5, cols=2)
    info_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_tbl.autofit = False
    info_tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '  <w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    ))
    cover_rows = [
        ("Giáo viên hướng dẫn", ":  ................................................"),
        ("Mã học phần", ":  IT6094 – Trình độ Đại học"),
        ("Nhóm thực hiện", ":  Nhóm 9"),
        ("Sinh viên thực hiện",
         ":  1. Nguyễn Việt Tiệp (2024603076)\n"
         "   2. Nguyễn Hoàng Nam (2024604192)\n"
         "   3. Nguyễn Duy Minh (2024603783)\n"
         "   4. Phan Hoài Nam (2024603476)\n"
         "   5. Nguyễn Ngọc Sáng (2024603109)"),
        ("Bộ dữ liệu & Thư viện", ":  MovieLens 100K – TensorFlow Recommenders"),
    ]
    for row, (k_txt, v_txt) in zip(info_tbl.rows, cover_rows):
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Cm(4.6)
        c1.width = Cm(8.6)
        c0.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        c1.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        for c, txt, bld in ((c0, k_txt, True), (c1, v_txt, False)):
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.2
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(txt)
            set_run_font(r, "Times New Roman", 13, bold=bld)

    _center_line(doc, "(Tài liệu lưu hành nội bộ)", 12, italic=True, space_before=28, space_after=6)
    _center_line(doc, "Hà Nội – Năm 2026", 13, bold=True, space_before=4, space_after=0)

    # ---------------- TRANG BÌA 2 (BÌA PHỤ) ----------------
    doc.add_page_break()
    _center_line(doc, "TRƯỜNG ĐẠI HỌC CÔNG NGHIỆP HÀ NỘI", 14, bold=True, space_before=4, space_after=2)
    _center_line(doc, "TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG", 13, bold=True, space_after=4)
    _center_line(doc, "────────────────────────────────────", 11, space_after=10, color=DARK_BLUE)

    _center_line(doc, "BÀI TẬP LỚN HỌC PHẦN TRÍ TUỆ NHÂN TẠO", 16, bold=True, space_before=8, space_after=4)
    _center_line(doc, "Mã học phần: IT6094", 13, italic=True, space_after=12)

    _center_line(doc, "ĐỀ TÀI: HỆ THỐNG GỢI Ý PHIM", 16, bold=True, color=DARK_BLUE, space_after=8)

    p_desc = doc.add_paragraph(style="Normal")
    p_desc.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_desc.paragraph_format.left_indent = Cm(0.8)
    p_desc.paragraph_format.right_indent = Cm(0.8)
    p_desc.paragraph_format.first_line_indent = Cm(0)
    p_desc.paragraph_format.line_spacing = 1.15
    p_desc.paragraph_format.space_after = Pt(14)
    rb = p_desc.add_run("Nội dung đăng ký thực hiện: ")
    set_run_font(rb, "Times New Roman", 12.5, bold=True)
    rd = p_desc.add_run(
        "Phát triển mô hình gợi ý phim bằng vector nhúng (Embedding) người dùng và phim trên thư viện "
        "TensorFlow Recommenders (TFRS); huấn luyện tác vụ truy xuất (Retrieval) kiến trúc Hai tháp "
        "(Two-Tower) với dữ liệu MovieLens 100K, khắc phục thiên lệch lấy mẫu âm trong lô bằng hiệu chỉnh "
        "Log-Q, mở rộng đặc trưng phụ, đánh giá qua FactorizedTopK cùng hệ thống độ đo xếp hạng lọc mục "
        "đã xem, và đóng gói chỉ mục truy xuất thời gian thực BruteForce SavedModel."
    )
    set_run_font(rd, "Times New Roman", 12.5, italic=True)

    _center_line(doc, "DANH SÁCH THÀNH VIÊN NHÓM 9", 13, bold=True, space_before=4, space_after=6)

    mtbl = doc.add_table(rows=1 + len(MEMBERS), cols=4)
    mtbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    mtbl.autofit = False
    mtbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="single" w:sz="6" w:space="0" w:color="1B365D"/>'
        '  <w:left w:val="single" w:sz="6" w:space="0" w:color="1B365D"/>'
        '  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="1B365D"/>'
        '  <w:right w:val="single" w:sz="6" w:space="0" w:color="1B365D"/>'
        '  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="7F8C8D"/>'
        '  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="7F8C8D"/>'
        "</w:tblBorders>"
    ))
    widths = [1.2, 2.8, 4.2, 6.6]
    headers = ["STT", "Mã sinh viên", "Họ và tên", "Vai trò & Hạng mục phụ trách chính"]
    for j, h in enumerate(headers):
        c = mtbl.rows[0].cells[j]
        c.width = Cm(widths[j])
        c._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="D9E2F3"/>'))
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(h)
        set_run_font(r, "Times New Roman", 12, bold=True)
    for i, m in enumerate(MEMBERS):
        row = mtbl.rows[i + 1]
        for j, val in enumerate(m):
            c = row.cells[j]
            c.width = Cm(widths[j])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j < 2 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(val)
            set_run_font(r, "Times New Roman", 12, bold=(j == 2))

    _center_line(
        doc,
        "Nguồn dữ liệu: https://grouplens.org/datasets/movielens/100k/\n"
        "Thư viện tham khảo: https://github.com/tensorflow/recommenders",
        11.5, italic=True, space_before=18, space_after=22,
    )
    _center_line(doc, "Hà Nội – Năm 2026", 13, bold=True, space_before=12, space_after=0)


def build_frontmatter(doc):
    """Khởi tạo Section nội dung (đánh số trang góc phải từ 1), Lời nói đầu, Mục lục và Chữ viết tắt."""
    start_content_section(doc)

    # MỤC LỤC TỰ ĐỘNG đặt ngay đầu phần nội dung theo đúng mẫu HaUI (trang 3 mẫu)
    add_toc_field(doc)

    # LỜI NÓI ĐẦU & DANH MỤC KÝ HIỆU
    doc.add_page_break()
    p_pre = doc.add_paragraph(style="Normal")
    p_pre.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_pre.paragraph_format.first_line_indent = Cm(0)
    p_pre.paragraph_format.space_after = Pt(10)
    rp = p_pre.add_run("LỜI NÓI ĐẦU")
    set_run_font(rp, "Times New Roman", 16, bold=True)

    add_para(
        doc,
        "Trong kỷ nguyên chuyển đổi số, sự bùng nổ của các nền tảng phân phối nội dung trực tuyến như "
        "Netflix, YouTube, Spotify hay các sàn thương mại điện tử đã đặt người dùng trước bài toán quá tải "
        "thông tin (information overload). Khi kho nội dung vượt ngưỡng hàng nghìn đến hàng triệu mục, người "
        "dùng không thể tự tìm kiếm thủ công những bộ phim phù hợp với sở thích cá nhân. Hệ thống gợi ý "
        "(Recommender Systems) vì vậy trở thành một trong những trụ cột ứng dụng quan trọng và tạo ra giá trị "
        "thực tiễn lớn nhất của Trí tuệ nhân tạo và Học sâu hiện đại."
    )
    add_para(
        doc,
        "Xuất phát từ yêu cầu của học phần Trí tuệ nhân tạo (Mã học phần: IT6094) tại Trường Công nghệ "
        "Thông tin và Truyền thông – Trường Đại học Công nghiệp Hà Nội, Nhóm 9 đã lựa chọn thực hiện đề tài "
        "“Hệ thống gợi ý phim” với định hướng trọng tâm: phát triển mô hình gợi ý phim dựa trên biểu diễn "
        "vector nhúng (Embedding) của người dùng và bộ phim trên nền tảng thư viện TensorFlow Recommenders "
        "(TFRS), huấn luyện tác vụ truy xuất ứng viên (Retrieval) theo kiến trúc mạng Hai tháp (Two-Tower) "
        "trên bộ dữ liệu chuẩn MovieLens 100K và đánh giá toàn diện qua độ đo FactorizedTopK."
    )
    add_para(
        doc,
        "Không dừng lại ở việc tái hiện nguyên mẫu tài liệu hướng dẫn của TensorFlow, nhóm đã đi sâu phân "
        "tích bản chất toán học của cơ chế lấy mẫu âm trong lô (In-Batch Negatives) trên phân bố dữ liệu "
        "đuôi dài (long-tail). Qua thực nghiệm kiểm chứng, nhóm phát hiện cấu hình TFRS mặc định bị suy giảm "
        "độ chính xác sau epoch đầu tiên do phạt quá mức các bộ phim phổ biến, từ đó áp dụng thành công kỹ "
        "thuật hiệu chỉnh thiên lệch lấy mẫu Log-Q kết hợp loại bỏ va chạm âm giả (Accidental Hits Removal), "
        "điều chuẩn L2 và tích hợp đặc trưng phụ (nhân khẩu học người dùng cùng 19 thể loại phim). Toàn bộ "
        "chương trình được thiết kế theo kiến trúc phần mềm mô-đun hóa, có bộ kiểm thử đơn vị tự động đối "
        "chiếu kết quả với tính toán giải tích, thực nghiệm lặp lại trên 5 hạt giống ngẫu nhiên độc lập "
        "(5 seeds) và xuất mô hình phục vụ thời gian thực dưới định dạng SavedModel."
    )
    add_para(
        doc,
        "Báo cáo được biên soạn thành hai chương chính theo đúng quy định trình bày Bài tập lớn của Nhà "
        "trường: Chương 1 trình bày hệ thống cơ sở lý thuyết về hệ gợi ý, biểu diễn nhúng, kiến trúc Hai "
        "tháp, hàm mục tiêu In-Batch Softmax có hiệu chỉnh Log-Q và hệ thống độ đo đánh giá; Chương 2 trình "
        "bày khảo sát dữ liệu MovieLens 100K, phân tích thiết kế phần mềm, quá trình triển khai chi tiết của "
        "từng thành viên trong nhóm, kết quả thực nghiệm đối sánh và đánh giá định tính. Nhóm xin chân thành "
        "cảm ơn các thầy cô giảng dạy học phần Trí tuệ nhân tạo đã định hướng đề tài và cung cấp nguồn tài "
        "liệu tham khảo quý báu để nhóm hoàn thành bài tập lớn này."
    )

    p_abbr = doc.add_paragraph(style="Normal")
    p_abbr.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_abbr.paragraph_format.first_line_indent = Cm(0)
    p_abbr.paragraph_format.space_before = Pt(10)
    p_abbr.paragraph_format.space_after = Pt(6)
    ra = p_abbr.add_run("DANH MỤC TỪ VIẾT TẮT VÀ KÝ HIỆU TOÁN HỌC")
    set_run_font(ra, "Times New Roman", 13, bold=True)

    add_styled_table(
        doc,
        headers=["Viết tắt / Ký hiệu", "Thuật ngữ tiếng Anh / Biểu thức", "Giải thích tiếng Việt"],
        rows=[
            ["ANN / ScaNN", "Approximate Nearest Neighbors", "Tìm kiếm lân cận gần nhất xấp xỉ quy mô lớn"],
            ["CF / MF", "Collaborative Filtering / Matrix Factorization", "Lọc cộng tác / Phân rã ma trận nhân tử ẩn"],
            ["CLI", "Command-Line Interface", "Giao diện điều khiển dòng lệnh của chương trình"],
            ["EDA", "Exploratory Data Analysis", "Phân tích khám phá và trực quan hóa dữ liệu"],
            ["NDCG@K", "Normalized Discounted Cumulative Gain", "Lợi ích tích lũy chiết khấu chuẩn hóa tại ngưỡng K"],
            ["OOV", "Out-Of-Vocabulary", "Phần tử nằm ngoài từ điển đã biết khi huấn luyện"],
            ["TFRS", "TensorFlow Recommenders", "Thư viện xây dựng hệ thống gợi ý trên TensorFlow/Keras"],
            ["t-SNE", "t-Distributed Stochastic Neighbor Embedding", "Phép chiếu giảm chiều phi tuyến bảo toàn cấu trúc lân cận"],
            ["U, I, d", "Users, Items, Embedding Dimension", "Tập người dùng (|U|=943), tập phim (|I|=1.682), số chiều nhúng"],
            ["u, v ∈ R^d", "Query & Candidate Embeddings", "Vector nhúng của người dùng và vector nhúng của bộ phim"],
        ],
        caption_text="Bảng 0.1 Danh mục các từ viết tắt và ký hiệu sử dụng trong báo cáo",
        col_widths_cm=[3.2, 5.5, 6.8],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=11.0,
    )


def build_chapter1(doc, fig_dir):
    """Chương 1: Cơ sở lý thuyết về hệ thống gợi ý và TensorFlow Recommenders."""
    add_chapter(doc, "Chương 1. Cơ sở lý thuyết về hệ thống gợi ý và TensorFlow Recommenders", page_break=True)

    # ---------------- 1.1 ----------------
    add_h2(doc, "1.1 Tổng quan bài toán hệ thống gợi ý (Recommender Systems)")
    add_para(
        doc,
        "Hệ thống gợi ý (Recommender System) là lớp các mô hình học máy và thuật toán lọc thông tin nhằm dự "
        "đoán mức độ quan tâm hoặc xác suất tương tác của một người dùng đối với một mục nội dung chưa từng "
        "tiếp cận trước đó. Khác với hệ thống tìm kiếm thông tin truyền thống (Information Retrieval) nơi "
        "người dùng phải chủ động nhập câu truy vấn từ khóa tường minh, hệ thống gợi ý coi chính hồ sơ và "
        "lịch sử hành vi của người dùng là truy vấn ngầm định để chủ động cá nhân hóa danh mục hiển thị."
    )
    add_para(
        doc,
        "Về mặt hình thức hóa toán học, gọi U = {u_1, u_2, ..., u_|U|} là tập hợp hữu hạn các người dùng và "
        "I = {i_1, i_2, ..., i_|I|} là tập hợp toàn bộ các mục nội dung (trong bài toán này là các bộ phim). "
        "Lịch sử tương tác giữa người dùng và phim được biểu diễn qua ma trận tương tác R có kích thước "
        "|U| × |I|. Trong thực tế, dữ liệu thu thập được chia thành hai dạng tín hiệu phản hồi cơ bản:"
    )
    add_bullet(
        doc,
        "Phản hồi tường minh (Explicit Feedback): ",
        "Người dùng trực tiếp bày tỏ mức độ yêu thích thông qua thang điểm định lượng, điển hình là điểm đánh "
        "giá từ 1 đến 5 sao trong bộ dữ liệu MovieLens. Ưu điểm của phản hồi tường minh là phản ánh rõ thái độ "
        "khen – chê, nhưng nhược điểm là số lượng thu thập rất hạn chế vì phần lớn người xem không chấm điểm."
    )
    add_bullet(
        doc,
        "Phản hồi ngầm định (Implicit Feedback): ",
        "Hệ thống ghi nhận hành vi quan sát được như lượt xem phim, lượt nhấp chuột, thời lượng xem hoặc sự "
        "kiện một người dùng đã chọn xem và để lại bình luận cho bộ phim đó. Trong bài toán truy xuất ứng viên "
        "(Retrieval) theo chuẩn của TensorFlow Recommenders, mỗi cặp tương tác (u, i) xuất hiện trong nhật ký "
        "được xem là một mẫu dương (positive interaction) y_ui = 1, thể hiện rằng bộ phim i phù hợp với thị "
        "hiếu của người dùng u hơn hàng nghìn bộ phim chưa được xem còn lại trong kho."
    )
    add_para(
        doc,
        "Đặc trưng nổi bật nhất của ma trận tương tác R trong mọi hệ thống thực tế là tính thưa cực độ "
        "(extreme sparsity). Ngay cả trên bộ dữ liệu MovieLens 100K đã được lọc để mỗi người dùng có tối "
        "thiểu 20 đánh giá, tổng số ô đã biết chỉ là 100.000 trên tổng số 943 × 1.682 = 1.586.126 cặp khả dĩ, "
        "tương ứng với độ thưa lên tới 93,70%. Trên các nền tảng công nghiệp quy mô hàng chục triệu mục, độ "
        "thưa thường vượt quá 99,99% và chi phí chấm điểm toàn bộ kho bằng một mạng nơ-ron sâu phức tạp cho "
        "từng yêu cầu trực tuyến là bất khả thi về mặt độ trễ."
    )
    add_para(
        doc,
        "Để giải quyết đồng thời bài toán chất lượng cá nhân hóa và ràng buộc độ trễ mili-giây, kiến trúc hệ "
        "thống gợi ý công nghiệp chuẩn (được Google áp dụng trên YouTube và Google Play, đồng thời là triết "
        "lý thiết kế cốt lõi của thư viện TensorFlow Recommenders) tách quy trình gợi ý thành hai giai đoạn "
        "nối tiếp nhau như minh họa tại Hình 1.1:"
    )

    add_figure(
        doc,
        fig_dir / "diag_two_stage_recsys.png",
        "Hình 1.1 Kiến trúc hệ thống gợi ý hiện đại gồm hai giai đoạn: Truy xuất (Retrieval) và Xếp hạng (Ranking)",
        width_cm=15.0,
    )

    add_styled_table(
        doc,
        headers=["Tiêu chí đối sánh", "Giai đoạn 1: Truy xuất (Retrieval)", "Giai đoạn 2: Xếp hạng (Ranking)"],
        rows=[
            ["Mục tiêu chính", "Sàng lọc nhanh tập con M ứng viên tiềm năng (M ≈ 50..100) từ toàn bộ kho N mục", "Chấm điểm chi tiết và sắp xếp chính xác thứ tự Top-K mục hiển thị cuối cùng (K ≈ 5..10)"],
            ["Không gian tìm kiếm", "Toàn bộ danh mục hệ thống (1.682 phim đến hàng chục triệu mục)", "Chỉ tập ứng viên nhỏ đã qua bước Truy xuất (vài chục đến vài trăm mục)"],
            ["Kiến trúc tiêu biểu", "Mạng Hai tháp (Two-Tower Embeddings) + Tích vô hướng + Chỉ mục ANN/BruteForce", "Mạng tương tác chéo đặc trưng sâu (DCN, Wide & Deep, Multi-gate Mixture-of-Experts)"],
            ["Tín hiệu huấn luyện", "Phản hồi ngầm định (cặp tương tác dương kết hợp mẫu âm trong lô)", "Phản hồi tường minh (điểm sao 1–5) hoặc đa mục tiêu (nhấp chuột, thời lượng xem)"],
            ["Độ đo đánh giá chuẩn", "FactorizedTopK, Recall@K, HitRate@K, Coverage@K", "RMSE, MAE (dự đoán điểm) hoặc NDCG@K, MAP (xếp hạng danh sách)"],
        ],
        caption_text="Bảng 1.1 So sánh đặc điểm kỹ thuật giữa giai đoạn Truy xuất và giai đoạn Xếp hạng",
        col_widths_cm=[3.5, 6.0, 6.0],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=11.0,
    )

    add_para(
        doc,
        "Đề tài của Nhóm 9 tập trung nghiên cứu sâu và giải quyết trọn vẹn Giai đoạn 1 – Tác vụ Truy xuất "
        "(Retrieval): nếu bộ truy xuất bỏ sót các bộ phim đúng sở thích của người dùng ngay từ vòng đầu, giai "
        "đoạn xếp hạng phía sau dù tinh vi đến đâu cũng không thể khôi phục lại được. Do đó, nâng cao khả "
        "năng thu hồi ứng viên đúng ở Top-K (đo bằng FactorizedTopK và Recall@K/NDCG@K) chính là bài toán nền "
        "tảng quyết định trần chất lượng của toàn bộ hệ thống gợi ý."
    )

    # ---------------- 1.2 ----------------
    add_h2(doc, "1.2 Các phương pháp gợi ý truyền thống và cơ sở đối sánh")
    add_h3(doc, "1.2.1 Phương pháp dựa trên độ phổ biến (Popularity Baseline) và mốc ngẫu nhiên")
    add_para(
        doc,
        "Trước khi triển khai các kiến trúc học sâu, quy trình kỹ thuật chuẩn luôn yêu cầu thiết lập các mô "
        "hình cơ sở (baselines) không phụ thuộc tham số phức tạp để kiểm chứng độ đo và định lượng mức cải "
        "thiện thực sự của thuật toán đề xuất. Hai mốc cơ sở quan trọng nhất trong bài toán truy xuất là mốc "
        "ngẫu nhiên (Random Baseline) và mốc độ phổ biến toàn cục (Popularity Baseline)."
    )
    add_para(
        doc,
        "Ở mốc ngẫu nhiên, mỗi cặp người dùng – phim (u, i) được gán điểm s_rand(u, i) ~ Uniform(0, 1). Khi "
        "đánh giá trên kho gồm |I| bộ phim mà không loại bỏ mục đã xem, xác suất lý thuyết để một bộ phim "
        "bất kỳ trong tập kiểm thử lọt vào danh sách Top-K tuân theo phân bố đều rời rạc:"
    )
    add_equation(doc, "E[ Top-K Accuracy_random ] = K / |I|", "1.1")
    add_para(
        doc,
        "Với |I| = 1.682 phim của MovieLens 100K, giá trị kỳ vọng ở K = 10 là 10 / 1682 ≈ 0,00595 (0,60%) và "
        "ở K = 100 là 100 / 1682 ≈ 0,05945 (5,95%). Sự khớp nhau giữa kết quả chạy mô phỏng và Công thức (1.1) "
        "là phép kiểm tra tin cậy để xác nhận pipeline đánh giá không mắc lỗi rò rỉ dữ liệu (data leakage)."
    )
    add_para(
        doc,
        "Ở mô hình Popularity Baseline, điểm gợi ý của mỗi bộ phim i được xác định bằng tần suất xuất hiện "
        "(số người dùng đã xem và đánh giá bộ phim đó) trên tập huấn luyện D_train, áp dụng đồng nhất cho mọi "
        "người dùng u:"
    )
    add_equation(doc, "s_pop(u, i) = count_train(i) = |{ (u', i') ∈ D_train : i' = i }|", "1.2")
    add_para(
        doc,
        "Do hiệu ứng đám đông trong ngành điện ảnh (một số ít phim bom tấn thu hút phần lớn khán giả), "
        "Popularity Baseline thường đạt độ chính xác trung bình khá cao và rất khó bị vượt qua nếu mô hình "
        "học sâu không được hiệu chỉnh đúng. Tuy nhiên, mô hình này hoàn toàn phi cá nhân hóa (mọi người dùng "
        "nhận cùng một danh sách gợi ý) và bỏ qua toàn bộ kho phim ngách ở phần đuôi dài."
    )

    add_h3(doc, "1.2.2 Lọc cộng tác lân cận và Phân rã ma trận (Collaborative Filtering & Matrix Factorization)")
    add_para(
        doc,
        "Lọc cộng tác (Collaborative Filtering – CF) khai thác trí tuệ đám đông dựa trên giả thuyết rằng "
        "những người dùng có lịch sử tương tác tương đồng trong quá khứ sẽ tiếp tục có thị hiếu giống nhau "
        "trong tương lai. Nhánh thứ nhất của CF là phương pháp dựa trên lân cận (Memory-based / Neighborhood "
        "CF), tính trực tiếp độ tương đồng Cosine hoặc tương quan Pearson giữa các hàng (User-based CF) hoặc "
        "giữa các cột (Item-based CF) của ma trận R:"
    )
    add_equation(doc, "sim_cos(i, j) = (r_.i · r_.j) / ( ||r_.i||_2 · ||r_.j||_2 )", "1.3")
    add_para(
        doc,
        "Nhánh thứ hai – có vai trò đặt nền móng trực tiếp cho kiến trúc học sâu hiện đại – là Phân rã ma "
        "trận nhân tử ẩn (Matrix Factorization – MF, Koren et al., 2009). Thay vì thao tác trên không gian "
        "gốc hàng nghìn chiều đầy ô trống, MF ánh xạ đồng thời mỗi người dùng u thành một vector nhân tử ẩn "
        "p_u ∈ R^d và mỗi bộ phim i thành một vector nhân tử ẩn q_i ∈ R^d (với d << min(|U|, |I|)), sao cho "
        "tích vô hướng của chúng xấp xỉ mức độ phù hợp:"
    )
    add_equation(doc, "s_MF(u, i) = ⟨p_u, q_i⟩ = p_uᵀ · q_i = ∑ (l = 1..d) p_{u,l} · q_{i,l}", "1.4")

    add_h3(doc, "1.2.3 Hạn chế của mô hình truyền thống và bài toán Khởi động lạnh (Cold-Start)")
    add_para(
        doc,
        "Mặc dù Phân rã ma trận cổ điển đạt hiệu quả tốt trên bài toán dự đoán điểm sao (tối ưu sai số bình "
        "phương trung bình MSE chỉ trên các ô đã quan sát kèm điều chuẩn Frobenius), các phương pháp truyền "
        "thống bộc lộ ba hạn chế lớn khi triển khai cho bài toán truy xuất Top-K thực tế:"
    )
    add_bullet(
        doc,
        "Lệch mục tiêu huấn luyện (Objective Mismatch): ",
        "MF truyền thống huấn luyện bằng hàm mất mát hồi quy điểm số (RMSE/MSE) chỉ trên những bộ phim người "
        "dùng đã chọn xem. Một mô hình dự đoán rất chính xác rằng người dùng chấm 4,2 hay 4,5 sao không đồng "
        "nghĩa với việc mô hình đó phân biệt tốt bộ phim người dùng muốn xem với 1.600 bộ phim không liên "
        "quan khác trong kho (Cremonesi et al., 2010)."
    )
    add_bullet(
        doc,
        "Không tận dụng được đặc trưng phụ và quan hệ phi tuyến: ",
        "Lọc cộng tác thuần ID không có cơ chế tự nhiên để kết hợp thông tin nhân khẩu học (tuổi, giới tính, "
        "nghề nghiệp), thể loại phim, văn bản tiêu đề hay ngữ cảnh thời gian qua các tầng biến đổi phi tuyến."
    )
    add_bullet(
        doc,
        "Bài toán khởi động lạnh (Cold-Start) và phim hiếm: ",
        "Với người dùng mới đăng ký hoặc bộ phim mới phát hành (chỉ có 1–2 lượt đánh giá), vector nhân tử ẩn "
        "thuần ID hầu như không nhận được tín hiệu cập nhật gradient, dẫn tới chất lượng gợi ý suy sụp."
    )

    add_styled_table(
        doc,
        headers=["Phương pháp", "Cá nhân hóa", "Tối ưu trực tiếp Top-K", "Tích hợp đặc trưng phụ", "Độ phức tạp truy xuất"],
        rows=[
            ["Popularity Baseline", "Không", "Không (thống kê tần suất)", "Không", "O(1) – danh sách cố định"],
            ["Neighborhood CF (k-NN)", "Có", "Không (tương đồng cục bộ)", "Rất hạn chế", "O(|I|) – tốn bộ nhớ O(|I|²)"],
            ["Matrix Factorization (MSE)", "Có", "Không (tối ưu sai số điểm sao)", "Khó mở rộng", "O(d·|I|) hoặc O(d·log|I|) với ANN"],
            ["Two-Tower Retrieval (TFRS)", "Có (sâu)", "Có (In-Batch Softmax + Log-Q)", "Linh hoạt (đa phương thức)", "O(d·|I|) hoặc O(d·log|I|) với ScaNN"],
        ],
        caption_text="Bảng 1.2 Đối sánh đặc tính kỹ thuật giữa các phương pháp truyền thống và Two-Tower TFRS",
        col_widths_cm=[3.6, 2.3, 3.4, 3.1, 3.1],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                    WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=10.5,
    )

    # ---------------- 1.3 ----------------
    add_h2(doc, "1.3 Biểu diễn Vector nhúng (Embedding) và Kiến trúc mạng Hai tháp (Two-Tower)")
    add_h3(doc, "1.3.1 Ánh xạ từ vựng và tầng nhúng (StringLookup & Embedding Layer)")
    add_para(
        doc,
        "Trong học sâu hiện đại, vector nhúng (Embedding) là kỹ thuật ánh xạ các thực thể rời rạc có số lượng "
        "lớn (như mã định danh người dùng user_id, mã phim item_id hay tên nghề nghiệp) từ biểu diễn one-hot "
        "thưa thớt sang một không gian vector thực liên tục, dày đặc (dense vector space) có số chiều thấp d. "
        "Quá trình này trong Keras và TFRS gồm hai bước ghép nối tuần tự:"
    )
    add_para(
        doc,
        "Bước thứ nhất là tầng tiền xử lý từ vựng tf.keras.layers.StringLookup(vocabulary=V, mask_token=None). "
        "Cho tập từ vựng V gồm |V| chuỗi định danh duy nhất đã sắp xếp trên dữ liệu huấn luyện, tầng "
        "StringLookup thiết lập song ánh từ mỗi phần tử thuộc V sang một chỉ số nguyên dương trong đoạn "
        "[1, |V|], đồng thời dành riêng chỉ số 0 cho các phần tử lạ nằm ngoài từ điển (Out-Of-Vocabulary – "
        "OOV). Cơ chế dự phòng chỉ số OOV đảm bảo hệ thống không bao giờ phát sinh lỗi dừng chương trình khi "
        "gặp người dùng mới hoặc phim mới trong quá trình vận hành thực tế."
    )
    add_para(
        doc,
        "Bước thứ hai là tầng nhúng tf.keras.layers.Embedding(|V| + 1, d), duy trì một ma trận tham số khả vi "
        "E ∈ R^{(|V|+1) × d}. Với một chuỗi định danh x có chỉ số tra cứu k = Lookup(x) ∈ {0, 1, ..., |V|}, "
        "phép nhúng tương đương với phép chọn dòng thứ k của ma trận E (hoặc nhân vector one-hot e_k với E):"
    )
    add_equation(doc, "emb(x) = e_k^T · E = E[ Lookup(x), : ] ∈ R^d", "1.5")
    add_para(
        doc,
        "Khác với mã hóa one-hot nơi mọi cặp thực thể khác nhau đều trực giao (tích vô hướng bằng 0), toàn bộ "
        "các phần tử của ma trận E được cập nhật liên tục bằng thuật toán lan truyền ngược (backpropagation). "
        "Nhờ vậy, hai bộ phim thường được cùng một nhóm khán giả yêu thích sẽ tự động dịch chuyển lại gần "
        "nhau trong không gian hình học R^d dù không hề chia sẻ từ khóa tên phim."
    )

    add_h3(doc, "1.3.2 Kiến trúc mạng Hai tháp: Tháp truy vấn (User Tower) và Tháp ứng viên (Movie Tower)")
    add_para(
        doc,
        "Mô hình Truy xuất Hai tháp (Two-Tower Retrieval Architecture, Covington et al., 2016; Yi et al., "
        "2019) tổ chức mạng nơ-ron thành hai nhánh biểu diễn độc lập nhưng cùng chiếu đầu ra vào một không "
        "gian Euclide chung d chiều như thể hiện chi tiết trên Hình 1.2:"
    )
    add_bullet(
        doc,
        "Tháp truy vấn – User / Query Tower ψ_U(x_u; θ_U): ",
        "Nhận đầu vào là tập đặc trưng x_u của người dùng (tối thiểu gồm user_id, mở rộng thêm giới tính, "
        "nhóm tuổi, nghề nghiệp) và biến đổi thành vector biểu diễn người dùng u = ψ_U(x_u) ∈ R^d."
    )
    add_bullet(
        doc,
        "Tháp ứng viên – Movie / Candidate Tower ψ_I(x_i; θ_I): ",
        "Nhận đầu vào là tập đặc trưng x_i của bộ phim (gồm item_id và tùy chọn vector đa nhãn 19 thể loại "
        "phim) và biến đổi thành vector biểu diễn phim v = ψ_I(x_i) ∈ R^d."
    )
    add_para(
        doc,
        "Mức độ phù hợp (affinity score) giữa người dùng u và bộ phim i được định nghĩa thông qua phép nhân "
        "tích vô hướng (dot product) giữa hai đầu ra của hai tháp:"
    )
    add_equation(doc, "s(u, i) = <ψ_U(x_u), ψ_I(x_i)> = u^T · v", "1.6")

    add_figure(
        doc,
        fig_dir / "diag_two_tower_arch.png",
        "Hình 1.2 Sơ đồ kiến trúc chi tiết mô hình Two-Tower Retrieval kết hợp hiệu chỉnh Log-Q trên TFRS",
        width_cm=15.3,
    )

    add_para(
        doc,
        "Ưu thế kiến trúc mang tính quyết định của mô hình Hai tháp nằm ở tính tách rời biểu diễn "
        "(representation decoupling): vector phim v = ψ_I(x_i) hoàn toàn không phụ thuộc vào người dùng đang "
        "truy vấn. Do đó, sau khi huấn luyện xong, hệ thống chỉ cần chạy Tháp phim đúng một lần ngoại tuyến "
        "(offline) để tính trước toàn bộ |I| = 1.682 vector phim và nạp vào chỉ mục tìm kiếm vector. Khi có "
        "yêu cầu gợi ý trực tuyến (online), hệ thống chỉ thực hiện một lượt truyền xuôi cực nhẹ qua Tháp "
        "người dùng để lấy vector u ∈ R^d rồi tìm Top-K vector v có tích vô hướng lớn nhất."
    )
    add_para(
        doc,
        "Đáng chú ý, như nhận xét trong tài liệu chính thức của TFRS (basic_retrieval), khi cả hai tháp chỉ "
        "sử dụng duy nhất tầng StringLookup + Embedding(d) trên định danh ID, kiến trúc ở Công thức (1.6) có "
        "cùng không gian tham số với Matrix Factorization ở Công thức (1.4), với tổng số tham số bằng "
        "(|U| + 1 + |I| + 1) × d = (944 + 1.683) × d = 2.627 × d. Sự khác biệt căn bản làm nên sức mạnh của "
        "Two-Tower TFRS nằm ở hàm mục tiêu huấn luyện truy xuất In-Batch Softmax và khả năng mở rộng mượt mà "
        "sang mạng sâu đa đặc trưng dưới đây."
    )

    add_h3(doc, "1.3.3 Tích hợp đặc trưng phụ (Side Features) và tầng chiếu phi tuyến")
    add_para(
        doc,
        "Để giảm sự phụ thuộc tuyệt đối vào ID rời rạc và cải thiện khả năng tổng quát hóa cho các bộ phim ít "
        "lượt tương tác, mỗi tháp có thể kết hợp đồng thời nhiều nguồn đặc trưng không đồng nhất (heterogeneous "
        "features) theo hướng dẫn Featurization và Deep Recommenders của TFRS. Cụ thể, trong kiến trúc mở "
        "rộng được nhóm thiết kế:"
    )
    add_para(
        doc,
        "Tại Tháp người dùng, thuộc tính tuổi liên tục được rời rạc hóa thành 7 nhóm lứa tuổi (age_bucket) "
        "theo các ngưỡng chuẩn của GroupLens [18, 25, 35, 45, 50, 56] nhằm nắm bắt hành vi phi tuyến theo "
        "vòng đời khán giả. Ba đặc trưng phân loại phụ gồm nghề nghiệp (21 nhãn), giới tính (2 nhãn) và nhóm "
        "tuổi (7 nhãn) được đưa qua các tầng nhúng phụ kích thước d_s = max(d/4, 4), nối ghép (concatenate) "
        "với vector nhúng ID e^(id)_u ∈ R^d rồi chiếu qua tầng kết nối đầy đủ Dense(d):"
    )
    add_equation(doc, "u = W_U · [ e_u^(id)  ‖  e_u^(occ)  ‖  e_u^(gen)  ‖  e_u^(age) ] + b_U  ∈  ℝᵈ", "1.7")
    add_para(
        doc,
        "Tại Tháp phim, vì một bộ phim có thể đồng thời thuộc nhiều thể loại (ví dụ Star Wars vừa là Action, "
        "Adventure, Romance, Sci-Fi vừa là War), thông tin thể loại được biểu diễn bằng vector nhị phân đa "
        "nhãn (multi-hot vector) g_i ∈ {0, 1}^19. Vector này đi qua tầng ẩn phi tuyến Dense(d/2, ReLU) để "
        "trích xuất tổ hợp thể loại đồng xuất hiện trước khi nối với vector nhúng mã phim e^(id)_i ∈ R^d và "
        "chiếu tuyến tính về không gian chung R^d:"
    )
    add_equation(doc, "v = W_I · [ e_i^(id)  ‖  ReLU(W_g · g_i + b_g) ] + b_I  ∈  ℝᵈ", "1.8")
    add_para(
        doc,
        "Lưu ý kỹ thuật quan trọng từ tài liệu Deep Recommenders của TFRS là tầng Dense cuối cùng của cả hai "
        "tháp không sử dụng hàm kích hoạt ReLU (linear projection), nhằm cho phép tọa độ của vector u và v "
        "nhận cả giá trị âm lẫn dương trên mọi hướng của không gian R^d, tránh hiện tượng ép tích vô hướng "
        "luôn không âm làm suy giảm khả năng biểu diễn sự đối lập thị hiếu."
    )

    # ---------------- 1.4 ----------------
    add_h2(doc, "1.4 Hàm mục tiêu Truy xuất (In-Batch Softmax) và Hiệu chỉnh thiên lệch lấy mẫu")
    add_h3(doc, "1.4.1 Hàm mất mát Softmax với mẫu âm trong lô (In-Batch Negatives)")
    add_para(
        doc,
        "Bài toán truy xuất có thể được mô hình hóa như một bài toán phân loại đa lớp cực lớn: cho người dùng "
        "u, dự đoán bộ phim tiếp theo v từ tập danh mục I gồm |I| lớp thông qua phân bố xác suất Softmax. Tuy "
        "nhiên, khi |I| lớn, việc tính mẫu số Softmax trên toàn bộ kho ở mỗi bước cập nhật tốn chi phí O(B·|I|·d). "
        "Tác vụ tfrs.tasks.Retrieval giải quyết triệt để nút thắt này bằng kỹ thuật lấy mẫu âm ngay trong lô "
        "(In-Batch Negatives)."
    )
    add_para(
        doc,
        "Xét một lô huấn luyện (mini-batch) kích thước B gồm các cặp tương tác dương {(u_1, v_1), ..., (u_B, v_B)}. "
        "Gọi U ∈ R^{B × d} và V ∈ R^{B × d} lần lượt là ma trận xếp chồng B vector người dùng và B vector phim "
        "trong lô. Chỉ bằng một phép nhân ma trận duy nhất trên CPU/GPU, ta thu được ma trận điểm tương đồng "
        "S = U · V^T ∈ R^{B × B}, trong đó phần tử trên đường chéo chính S_{m,m} = <u_m, v_m> là điểm của cặp "
        "dương thật, còn B − 1 phần tử ngoài đường chéo S_{m,n} (n ≠ m) đóng vai trò các mẫu âm. Hàm mất mát "
        "Cross-Entropy tổng trên lô có dạng:"
    )
    add_equation(doc, "L_batch(θ) = − ∑ (m=1..B) log [ exp(⟨u_m, v_m⟩) / ∑ (n=1..B) exp(⟨u_m, v_n⟩) ]", "1.9")

    add_h3(doc, "1.4.2 Phân tích toán học hiện tượng thiên lệch phổ biến và hiệu chỉnh Log-Q")
    add_para(
        doc,
        "Công thức (1.9) là cấu hình mặc định trong ví dụ mở đầu của TFRS, nhưng ẩn chứa một thiên lệch thống "
        "kê nghiêm trọng khi dữ liệu tuân theo phân bố đuôi dài (power-law / long-tail distribution). Trong "
        "lô dữ liệu được lấy mẫu ngẫu nhiên từ các lượt tương tác lịch sử, xác suất một bộ phim v xuất hiện "
        "trong lô tỉ lệ thuận với tần suất phổ biến của nó q(v) = count(v) / |D_train|. Những bộ phim ăn khách "
        "nhất sẽ xuất hiện lặp đi lặp lại trong hầu hết các lô và liên tục bị ép điểm xuống ở mẫu số của "
        "Công thức (1.9) với tư cách mẫu âm của những người dùng khác."
    )
    add_para(
        doc,
        "Theo chứng minh lý thuyết của Yi et al. (Google Research, RecSys 2019) đối với bài toán Sampled "
        "Softmax, nếu không hiệu chỉnh xác suất lấy mẫu q(v), hàm điểm tối ưu s*(u, v) hội tụ về tỷ số "
        "log [ P(v | u) / q(v) ] + C(u) thay vì log P(v | u) + C(u). Hệ quả là khi dùng trực tiếp s*(u, v) để "
        "truy xuất Top-K trên toàn kho, các bộ phim phổ biến có q(v) lớn bị trừ đi một lượng log q(v) rất lớn "
        "và bị đẩy khỏi danh sách gợi ý ngay sau vài epoch huấn luyện đầu tiên! Để khôi phục ước lượng không "
        "chệch của xác suất hậu nghiệm P(v | u), TFRS cung cấp cơ chế hiệu chỉnh Log-Q thông qua tham số "
        "candidate_sampling_probability, điều chỉnh logit trong quá trình huấn luyện thành:"
    )
    add_equation(doc, "s^c(u_m, v_n) = <u_m, v_n> - log q(v_n)", "1.10")
    add_para(
        doc,
        "Khi huấn luyện với logit đã hiệu chỉnh s^c(u_m, v_n) ở Công thức (1.10), để s^c(u_m, v_n) hội tụ về "
        "log [ P(v_n | u_m) / q(v_n) ], bản thân tích vô hướng <u_m, v_n> buộc phải hội tụ đúng về log P(v_n | u_m) "
        "(sai khác hằng số phụ thuộc u_m). Nhờ đó, khi suy luận trực tuyến chỉ bằng tích vô hướng <u, v>, thứ "
        "tự xếp hạng phản ánh chính xác xác suất người dùng u quan tâm đến bộ phim v."
    )

    add_h3(doc, "1.4.3 Loại bỏ va chạm âm giả (Accidental Hits Removal) và điều chuẩn L2")
    add_para(
        doc,
        "Bên cạnh thiên lệch tần suất, khi kích thước lô B khá lớn (ví dụ B = 2.048 trên tổng số 1.682 bộ "
        "phim), theo nguyên lý Dirichlet chắc chắn xảy ra hiện tượng hai mẫu khác nhau m ≠ n trong cùng một "
        "lô cùng tương tác với chính một bộ phim (v_n = v_m). Nếu giữ nguyên mẫu số của Công thức (1.9), bộ "
        "phim dương thật v_m vừa được kéo lên ở tử số lại vừa bị đẩy xuống ở mẫu số tại cột n — hiện tượng "
        "này gọi là va chạm âm giả (accidental hit). Khi bật cờ remove_accidental_hits=True kèm định danh "
        "candidate_ids trong TFRS, tầng RemoveAccidentalHits sẽ triệt tiêu các vị trí trùng mã phim (n ≠ m "
        "nhưng id(v_n) = id(v_m)) bằng cách trừ một hằng số dương rất lớn M_inf ≈ 10^9 trước khi lấy hàm mũ. "
        "Kết hợp thêm thành phần điều chuẩn L2 (weight decay λ) trên ma trận nhúng để ngăn quá khớp cho các "
        "phim ít dữ liệu, hàm mục tiêu tổng quát của mô hình đề xuất là:"
    )
    add_equation(
        doc,
        "L_total(θ) = - ∑_{m=1..B} log [ exp(s^c_{m,m}) / ( exp(s^c_{m,m}) + ∑_{n≠m, v_n≠v_m} exp(s^c_{m,n}) ) ] + λ·||E||_F^2",
        "1.11",
    )

    # ---------------- 1.5 ----------------
    add_h2(doc, "1.5 Hệ thống độ đo đánh giá và Cơ chế lập chỉ mục truy xuất nhanh")
    add_h3(doc, "1.5.1 Độ đo chuẩn FactorizedTopK trên toàn bộ tập ứng viên")
    add_para(
        doc,
        "Trong quá trình huấn luyện ta chỉ dùng các mẫu âm trong lô để tăng tốc tính đạo hàm, nhưng khi đánh "
        "giá mô hình trên tập kiểm định (validation) và tập kiểm thử (test), việc đo độ chính xác chỉ trong "
        "phạm vi lô sẽ phụ thuộc vào kích thước lô và cho kết quả lạc quan giả tạo. Vì vậy, thư viện TFRS quy "
        "định đánh giá mô hình truy xuất bằng độ đo chuẩn tfrs.metrics.FactorizedTopK trên toàn bộ kho ứng "
        "viên I (|I| = 1.682 phim)."
    )
    add_para(
        doc,
        "Cụ thể, với mỗi cặp tương tác kiểm thử (u, i*) ∈ D_test (gồm N_test = 20.000 cặp), mô hình tính điểm "
        "tương đồng s(u, j) với mọi bộ phim j ∈ I và xác định hạng (rank) của bộ phim thật i* dựa trên số "
        "lượng phim trong toàn kho có điểm cao hơn hẳn i*. Độ đo FactorizedTopK tại ngưỡng K (top_k_categorical_accuracy) "
        "được tính bằng tỉ lệ phần trăm các cặp kiểm thử có hạng nhỏ hơn K:"
    )
    add_equation(
        doc,
        "FactorizedTopK@K = (1 / |D_test|) · ∑_{(u, i*) ∈ D_test} I( |{ j ∈ I : s(u, j) > s(u, i*) }| < K )",
        "1.12",
    )
    add_para(
        doc,
        "Cần lưu ý một đặc điểm học thuật rất quan trọng của FactorizedTopK@K trong TFRS (đã được chính tác "
        "giả TFRS giải thích trong tài liệu basic_retrieval): khi chấm điểm trên toàn bộ tập I, FactorizedTopK "
        "không loại trừ những bộ phim mà người dùng u đã xem trong tập huấn luyện D_train. Vì trung bình mỗi "
        "người dùng trong MovieLens 100K đã xem khoảng 85 bộ phim ở tập huấn luyện và một mô hình học tốt sẽ "
        "chấm điểm cao cho cả những phim người đó từng thích, nhiều vị trí đầu trong Top-10 chưa lọc sẽ bị "
        "chiếm bởi phim đã xem ở tập train, làm giá trị số học của FactorizedTopK@10 thường chỉ ở mức 5% – 6%."
    )

    add_h3(doc, "1.5.2 Các độ đo xếp hạng thực tế có lọc mục đã xem và Độ phủ danh mục")
    add_para(
        doc,
        "Để bổ trợ cho FactorizedTopK và phản ánh sát nhất trải nghiệm thực tế của người dùng cuối (hệ thống "
        "chỉ gợi ý những bộ phim mới mà người dùng chưa từng xem), nhóm cài đặt thêm bộ độ đo xếp hạng theo "
        "từng người dùng có lọc mục đã xem (Filtered User-Level Ranking Metrics). Với mỗi người dùng u có tập "
        "phim đã biết ở quá khứ S_u (tập train ∪ val) và tập phim tương tác ở tập kiểm thử R_u ≠ ∅, hệ thống "
        "gán s'(u, j) = -∞ với mọi j ∈ S_u rồi trích danh sách K phim có điểm cao nhất L_K(u) = (j_1, ..., j_K). "
        "Bốn độ đo chất lượng xếp hạng và một độ đo đa dạng hệ thống được định nghĩa lần lượt như sau:"
    )
    add_equation(doc, "HitRate@K = (1 / |U_test|) · ∑_{u ∈ U_test} I( |L_K(u) ∩ R_u| > 0 )", "1.13")
    add_equation(doc, "Precision@K = (1 / |U_test|) · ∑_{u ∈ U_test} |L_K(u) ∩ R_u| / K", "1.14")
    add_equation(doc, "Recall@K = (1 / |U_test|) · ∑_{u ∈ U_test} |L_K(u) ∩ R_u| / |R_u|", "1.15")
    add_equation(
        doc,
        "NDCG@K = (1 / |U_test|) · ∑_{u ∈ U_test} [ (∑_{r=1..K} I(j_r ∈ R_u) / log_2(r + 1)) / IDCG_u@K ]",
        "1.16",
    )
    add_equation(doc, "Coverage@K = | ⋃_{u ∈ U} L_K(u) | / |I|", "1.17")

    add_styled_table(
        doc,
        headers=["Tên độ đo", "Đơn vị tính", "Lọc phim đã xem", "Ý nghĩa đánh giá thực tiễn"],
        rows=[
            ["FactorizedTopK@K", "Theo cặp (u, i*) ∈ D_test", "Không (chuẩn TFRS)", "Xác suất một lượt xem ẩn nằm trong K phim điểm cao nhất toàn kho"],
            ["HitRate@K", "Theo người dùng u ∈ U_test", "Có", "Tỉ lệ người dùng nhận được ít nhất 1 bộ phim đúng sở thích trong Top-K"],
            ["Precision@K", "Theo người dùng u ∈ U_test", "Có", "Mật độ phim phù hợp trong K vị trí gợi ý hiển thị trên màn hình"],
            ["Recall@K", "Theo người dùng u ∈ U_test", "Có", "Tỉ lệ thu hồi được trên tổng số phim người dùng thực sự xem ở tập test"],
            ["NDCG@K", "Theo người dùng u ∈ U_test", "Có", "Đánh giá chất lượng thứ tự xếp hạng (trúng ở hạng 1 có trọng số cao hơn hạng K)"],
            ["Coverage@K", "Toàn hệ thống", "Có", "Tỉ lệ phần trăm kho phim được giới thiệu tới ít nhất một người dùng (độ đa dạng)"],
        ],
        caption_text="Bảng 1.3 Tổng hợp hệ thống độ đo đánh giá mô hình gợi ý sử dụng trong đề tài",
        col_widths_cm=[3.2, 3.4, 2.7, 6.2],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=10.5,
    )

    add_h3(doc, "1.5.3 Cơ chế phục vụ truy xuất BruteForce và Lân cận xấp xỉ (ANN / ScaNN)")
    add_para(
        doc,
        "Khi chuyển mô hình Hai tháp từ giai đoạn huấn luyện sang giai đoạn triển khai phục vụ (Model Serving), "
        "thư viện TFRS cung cấp hai lớp lập chỉ mục chuyên dụng có cùng giao diện đầu vào – đầu ra:"
    )
    add_bullet(
        doc,
        "Chỉ mục chính xác tfrs.layers.factorized_top_k.BruteForce: ",
        "Lưu trữ trực tiếp ma trận vector nhúng đã tiền tính toán của toàn bộ |I| bộ phim ứng viên ngay trong "
        "đồ thị TensorFlow cùng với Tháp người dùng. Khi nhận một mã user_id thô dạng chuỗi, tầng này tính "
        "vector u, nhân ma trận với toàn bộ |I| vector phim và gọi phép chọn tf.math.top_k chính xác tuyệt đối. "
        "Với quy mô vừa phải như MovieLens 100K (1.682 phim × 32 chiều ≈ 215 KB), BruteForce đạt độ chính xác "
        "100% không xấp xỉ với thời gian phản hồi chỉ khoảng 1 – 2 mili-giây trên CPU."
    )
    add_bullet(
        doc,
        "Chỉ mục xấp xỉ quy mô lớn tfrs.layers.factorized_top_k.ScaNN: ",
        "Khi danh mục mở rộng lên hàng triệu đến hàng chục triệu mục, TFRS tích hợp thuật toán ScaNN (Scalable "
        "Nearest Neighbors của Google Research, dựa trên lượng tử hóa vector dị hướng – anisotropic vector "
        "quantization) để tìm Top-K dưới tuyến tính với tốc độ nhanh hơn hàng chục lần trong khi chỉ giảm "
        "không đáng kể độ thu hồi. Cả hai tầng đều xuất được trực tiếp sang định dạng chuẩn tf.saved_model để "
        "nhúng vào dịch vụ TensorFlow Serving hoặc ứng dụng Python độc lập."
    )

    # ---------------- 1.6 ----------------
    add_h2(doc, "1.6 Tổng quan thư viện TensorFlow Recommenders (TFRS)")
    add_para(
        doc,
        "TensorFlow Recommenders (TFRS) là thư viện mã nguồn mở chính thức do nhóm nghiên cứu Google Brain / "
        "TensorFlow phát triển trên nền tảng TensorFlow 2.x và Keras API, được thiết kế chuyên biệt cho toàn "
        "bộ vòng đời phát triển hệ thống khuyến nghị hiện đại: từ tiền xử lý đặc trưng, định nghĩa kiến trúc "
        "mạng biểu diễn, huấn luyện đơn nhiệm hoặc đa nhiệm, đánh giá trên toàn kho ứng viên cho tới xuất mô "
        "hình triển khai sản xuất. Kiến trúc phần mềm của TFRS được tổ chức chặt chẽ thành bốn gói thành phần:"
    )
    add_bullet(
        doc,
        "Lớp mô hình cơ sở (tfrs.models.Model): ",
        "Kế thừa trực tiếp từ tf.keras.Model nhưng trừu tượng hóa vòng lặp train_step và test_step thông qua "
        "phương thức duy nhất compute_loss(features, training). Thiết kế này cho phép kỹ sư định nghĩa tự do "
        "các kiến trúc mạng nhiều nhánh phức tạp mà vẫn tận dụng trọn vẹn hệ sinh thái Keras như optimizers, "
        "callbacks (EarlyStopping, TensorBoard) và cơ chế lưu trữ trọng số."
    )
    add_bullet(
        doc,
        "Các tác vụ mục tiêu (tfrs.tasks): ",
        "Đóng gói hàm mất mát và luồng cập nhật độ đo cho hai bài toán cốt lõi là tfrs.tasks.Retrieval (truy "
        "xuất In-Batch Softmax hỗ trợ nhiệt độ temperature, hiệu chỉnh xác suất lấy mẫu Log-Q, loại bỏ "
        "accidental hits và khai phá mẫu âm khó hard negative mining) cùng tfrs.tasks.Ranking (hồi quy điểm "
        "đánh giá hoặc phân loại nhị phân lượt nhấp). Hai tác vụ này có thể cộng trọng số để huấn luyện mô "
        "hình đa nhiệm (Multi-task Learning)."
    )
    add_bullet(
        doc,
        "Các độ đo toàn kho (tfrs.metrics): ",
        "Cung cấp FactorizedTopK tính toán chính xác hoặc xấp xỉ các chỉ số Top-K categorical accuracy trên "
        "tập ứng viên truyền dưới dạng luồng tf.data.Dataset theo từng lô nhỏ, giúp không tràn bộ nhớ RAM/VRAM."
    )
    add_bullet(
        doc,
        "Các tầng tương tác và lập chỉ mục (tfrs.layers): ",
        "Bao gồm các tầng truy xuất nhanh factorized_top_k (BruteForce, Streaming, ScaNN), các tầng hàm mất "
        "mát chuyên biệt (SamplingProbablityCorrection, RemoveAccidentalHits) và tầng mạng chéo đặc trưng "
        "Deep & Cross Network (tfrs.layers.dcn.Cross)."
    )
    add_para(
        doc,
        "Toàn bộ nền tảng lý thuyết, công thức toán học từ (1.1) đến (1.17) và kiến trúc mô-đun của TFRS "
        "trình bày trong Chương 1 là kim chỉ nam trực tiếp để Nhóm 9 thiết kế quy trình tiền xử lý dữ liệu, "
        "xây dựng chương trình thực nghiệm, phát hiện và khắc phục thiên lệch lấy mẫu trên bộ dữ liệu "
        "MovieLens 100K ở Chương 2 tiếp theo."
    )
