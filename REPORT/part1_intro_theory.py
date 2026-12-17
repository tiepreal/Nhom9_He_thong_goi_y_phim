"""Phần 1 Báo cáo BTL Học phần Trí tuệ nhân tạo (IT6094 - HaUI):
- Trang bìa chuẩn Khoa CNTT&TT HaUI (giống mẫu tham khảo BTL_TTNT.docx)
- LỜI MỞ ĐẦU, MỤC LỤC, DANH MỤC HÌNH ẢNH, DANH MỤC BẢNG BIỂU
- CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI
- CHƯƠNG 2: CƠ SỞ LÝ THUYẾT
"""
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Cm, Pt

from REPORT.docx_helpers import (
    BLACK,
    NAVY,
    add_bullet,
    add_chapter,
    add_figure,
    add_h2,
    add_h3,
    add_omml_equation,
    add_para,
    add_styled_table,
    add_toc_and_lists,
    mdelim,
    mfrac,
    mnary,
    mr,
    msub,
    msubsup,
    msup,
    mt,
    set_run_font,
    start_content_section,
)

MEMBERS = [
    ("Nguyễn Việt Tiệp", "2024603076"),
    ("Nguyễn Hoàng Nam", "2024604192"),
    ("Nguyễn Duy Minh", "2024603783"),
    ("Phan Hoài Nam", "2024603476"),
    ("Nguyễn Ngọc Sáng", "2024603109"),
]


def _center_p(doc, text, size_pt=14, bold=False, color=BLACK, sb=0, sa=4, ls=1.15):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = ls
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after = Pt(sa)
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", size_pt, bold=bold, color=color)
    return p


def build_cover_and_frontmatter(doc, banner_path):
    """Trang bìa giống hệt mẫu BTL_TTNT Khoa CNTT&TT HaUI + Lời mở đầu + Mục lục + Danh mục hình/bảng."""
    _center_p(doc, "ĐẠI HỌC CÔNG NGHIỆP HÀ NỘI", 15, bold=True, sb=6, sa=4)
    _center_p(doc, "KHOA CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG", 14, bold=True, sa=2)
    _center_p(doc, "======***======", 12, bold=True, sa=6)

    p_ban = doc.add_paragraph(style="Normal")
    p_ban.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ban.paragraph_format.first_line_indent = Cm(0)
    p_ban.paragraph_format.space_before = Pt(2)
    p_ban.paragraph_format.space_after = Pt(4)
    p_ban.add_run().add_picture(str(banner_path), width=Cm(10.8))

    _center_p(doc, "======***======", 12, bold=True, sa=22)

    _center_p(doc, "BÁO CÁO BTL THUỘC HỌC PHẦN", 17, bold=False, sb=6, sa=2)
    _center_p(doc, "TRÍ TUỆ NHÂN TẠO", 17, bold=False, sa=18)

    _center_p(
        doc,
        "HỆ THỐNG GỢI Ý PHIM BẰNG VECTOR NHÚNG\nTRÊN TENSORFLOW RECOMMENDERS",
        21, bold=True, color=NAVY, sa=26, ls=1.25,
    )

    # Bảng thông tin GVHD / Lớp / Nhóm / Sinh viên giống hệt mẫu BTL_TTNT
    tbl = doc.add_table(rows=3 + len(MEMBERS), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '  <w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    ))
    info_rows = [
        ("GVHD:", "................................................", True),
        ("Mã học phần:", "IT6094", True),
        ("Nhóm:", "9", False),
    ]
    for idx, (name, msv) in enumerate(MEMBERS):
        lbl = "Sinh viên thực hiện:" if idx == 0 else ""
        info_rows.append((lbl, f"{name} - {msv}", False))

    for row, (k_txt, v_txt, v_bold) in zip(tbl.rows, info_rows):
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Cm(5.0)
        c1.width = Cm(7.8)
        c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for c, txt, bld in ((c0, k_txt, True), (c1, v_txt, v_bold)):
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.25
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(txt)
            set_run_font(r, "Times New Roman", 13, bold=bld)

    _center_p(doc, "Hà Nội, 2026", 13, bold=False, sb=34, sa=0)

    # ---------------- SECTION 2: LỜI MỞ ĐẦU + MỤC LỤC + DANH MỤC ----------------
    start_content_section(doc)

    add_chapter(doc, "LỜI MỞ ĐẦU", page_break=False)
    add_para(
        doc,
        "Trong bối cảnh nền kinh tế số và các dịch vụ giải trí trực tuyến phát triển bùng nổ, các nền tảng "
        "phân phối nội dung đa phương tiện như Netflix, YouTube, Disney+ hay các sàn thương mại điện tử đang "
        "lưu trữ kho dữ liệu lên tới hàng chục nghìn đến hàng chục triệu danh mục. Sự phong phú này mang lại "
        "nhiều lựa chọn nhưng đồng thời đẩy người dùng vào tình trạng quá tải thông tin (information overload), "
        "khi việc tìm kiếm thủ công bằng từ khóa không thể khám phá hết những tác phẩm phù hợp với gu thưởng "
        "thức riêng. Hệ thống gợi ý (Recommender Systems) vì vậy đã trở thành một trong những lĩnh vực cốt lõi "
        "và mang lại giá trị ứng dụng cao nhất của Trí tuệ nhân tạo (Artificial Intelligence) và Học sâu (Deep Learning)."
    )
    add_para(
        doc,
        "Các phương pháp gợi ý truyền thống như gợi ý theo độ phổ biến (Popularity) hay lọc cộng tác dựa trên "
        "ma trận lân cận thường vấp phải rào cản lớn khi ma trận tương tác người dùng – vật phẩm cực kỳ thưa "
        "thớt (trên 93% các ô chưa có dữ liệu), khó mở rộng quy mô truy vấn thời gian thực và không tận dụng "
        "được các thông tin đặc trưng phụ như nhân khẩu học hay thể loại phim. Sự ra đời của biểu diễn Vector "
        "nhúng (Embedding) kết hợp kiến trúc mạng nơ-ron Hai tháp (Two-Tower Retrieval) trên thư viện chuyên "
        "dụng TensorFlow Recommenders (TFRS) của Google đã giải quyết hiệu quả bài toán này nhờ khả năng ánh "
        "xạ người dùng và bộ phim vào chung một không gian hình học liên tục."
    )
    add_para(
        doc,
        "Xuất phát từ ý nghĩa khoa học và thực tiễn đó, Nhóm 9 thực hiện đề tài Bài tập lớn “Hệ thống gợi ý "
        "phim” thuộc học phần Trí tuệ nhân tạo (IT6094), tập trung phát triển mô hình truy xuất phim bằng "
        "Vector nhúng người dùng và phim trên thư viện TensorFlow Recommenders, huấn luyện trên bộ dữ liệu "
        "chuẩn MovieLens 100K và đánh giá toàn diện qua độ đo FactorizedTopK. Đặc biệt, thông qua phân tích "
        "toán học và kiểm chứng thực nghiệm, nhóm đã phát hiện và khắc phục thành công hiện tượng thiên lệch "
        "lấy mẫu âm trong lô (In-Batch Sampling Bias) của cấu hình TFRS cơ sở bằng kỹ thuật hiệu chỉnh Log-Q, "
        "loại bỏ va chạm âm giả (Accidental Hits Removal), điều chuẩn L2 và mở rộng đặc trưng phụ."
    )
    add_para(
        doc,
        "Nội dung báo cáo được tổ chức chặt chẽ thành 6 chương: Chương 1 giới thiệu tổng quan đề tài, mục "
        "tiêu, phạm vi và bộ dữ liệu; Chương 2 trình bày cơ sở lý thuyết về hệ thống gợi ý, phân rã ma trận, "
        "vector nhúng, mạng Hai tháp và thư viện TFRS; Chương 3 phân tích khám phá dữ liệu (EDA) và quy trình "
        "tiền xử lý; Chương 4 trình bày chi tiết thiết kế kiến trúc hệ thống, cấu trúc từng lớp mạng, tham số "
        "và thuật toán tối ưu; Chương 5 trình bày kết quả thực nghiệm đa hạt giống (5 seeds), nghiên cứu cắt "
        "bỏ (Ablation Study), trực quan hóa không gian nhúng t-SNE và ứng dụng demo; Chương 6 tổng kết các kết "
        "quả đạt được, hạn chế và hướng phát triển. Trong quá trình thực hiện, nhóm xin chân thành cảm ơn sự "
        "giảng dạy và định hướng tận tình của giảng viên học phần Trí tuệ nhân tạo và rất mong nhận được các ý "
        "kiến đóng góp để đề tài ngày càng hoàn thiện hơn."
    )

    add_toc_and_lists(doc)


def build_chapter1_intro(doc, fig_dir, eda):
    """CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI."""
    add_chapter(doc, "CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI", page_break=True)

    add_h2(doc, "1.1. Đặt vấn đề")
    add_para(
        doc,
        "Trên các dịch vụ xem phim trực tuyến hiện đại, trải nghiệm giữ chân khán giả phụ thuộc trực tiếp vào "
        "khả năng đề xuất đúng bộ phim mà người dùng muốn xem ngay tại thời điểm họ mở ứng dụng. Theo các báo "
        "cáo công nghiệp từ Netflix và YouTube, hơn 70% – 80% tổng số giờ xem trên nền tảng đến từ danh sách "
        "gợi ý tự động trên trang chủ chứ không phải từ thanh công cụ tìm kiếm chủ động. Lý do là phần lớn "
        "người xem không nhớ chính xác tên phim hoặc chưa từng biết tới sự tồn tại của hàng nghìn bộ phim hay "
        "nằm sâu trong kho lưu trữ."
    )
    add_para(
        doc,
        "Bài toán xây dựng hệ thống gợi ý phim đặt ra ba thách thức kỹ thuật cốt lõi của lĩnh vực Trí tuệ nhân "
        "tạo. Thứ nhất là độ thưa dữ liệu cực lớn (extreme sparsity): một khán giả thông thường chỉ xem vài "
        "chục đến vài trăm bộ phim trong tổng số hàng nghìn tác phẩm, khiến hơn 93% – 99% ma trận tương tác bị "
        "khuyết thiếu. Thứ hai là hiệu ứng phân bố đuôi dài (long-tail distribution): một nhóm nhỏ các phim "
        "bom tấn thu hút phần lớn lượt xem trong khi hàng nghìn bộ phim chất lượng khác có rất ít lượt đánh "
        "giá, dễ làm mô hình học máy bị thiên lệch (bias). Thứ ba là yêu cầu khắt khe về tốc độ truy xuất trực "
        "tuyến: khi người dùng truy cập, hệ thống phải sàng lọc toàn bộ danh mục phim và trả về danh sách gợi "
        "ý chỉ trong vài mili-giây."
    )
    add_para(
        doc,
        "Các phương pháp cổ điển như xếp hạng theo độ phổ biến toàn cục không mang tính cá nhân hóa (mọi người "
        "đều nhận cùng một danh sách), trong khi lọc cộng tác lân cận truyền thống tính toán chậm và khó kết "
        "hợp thông tin hồ sơ người dùng hay thể loại phim. Để giải quyết trọn vẹn các thách thức trên, kiến "
        "trúc học sâu Hai tháp (Two-Tower Architecture) dựa trên Vector nhúng (Embedding) triển khai bằng thư "
        "viện TensorFlow Recommenders (TFRS) đã trở thành tiêu chuẩn hiện đại trong các hệ thống truy xuất "
        "ứng viên (Candidate Retrieval). Xuất phát từ yêu cầu thực tiễn và học thuật đó, Nhóm 9 lựa chọn nghiên "
        "cứu và xây dựng hoàn chỉnh đề tài “Hệ thống gợi ý phim” trên bộ dữ liệu chuẩn MovieLens 100K."
    )

    add_h2(doc, "1.2. Mục tiêu đề tài")
    add_para(
        doc,
        "Đề tài hướng tới ba nhóm mục tiêu cụ thể về mặt lý thuyết, kỹ thuật phần mềm và chỉ tiêu thực nghiệm "
        "định lượng như sau:"
    )
    add_bullet(
        doc,
        "Mục tiêu về lý thuyết: ",
        "Nghiên cứu và hệ thống hóa bài bản cơ sở lý thuyết của hệ thống gợi ý hai giai đoạn (Truy xuất – Xếp "
        "hạng), cơ chế ánh xạ định danh rời rạc sang không gian Vector nhúng liên tục (StringLookup & Embedding), "
        "kiến trúc mạng nơ-ron Hai tháp (User Tower & Movie Tower), hàm mất mát In-Batch Softmax Cross-Entropy "
        "và cơ sở toán học của kỹ thuật hiệu chỉnh thiên lệch lấy mẫu Log-Q trên dữ liệu phân bố đuôi dài."
    )
    add_bullet(
        doc,
        "Mục tiêu về thực nghiệm và phát triển chương trình: ",
        "Xây dựng hoàn chỉnh hệ thống phần mềm gợi ý phim mô-đun hóa bằng ngôn ngữ Python và thư viện "
        "TensorFlow Recommenders trên bộ dữ liệu MovieLens 100K. Cài đặt đầy đủ các mô hình cơ sở (Random "
        "Baseline, Popularity Baseline) và mô hình Two-Tower gốc của tài liệu TFRS để làm mốc đối chứng khách "
        "quan; trên cơ sở đó phát triển hai phiên bản mô hình cải tiến gồm Two-Tower hiệu chỉnh Log-Q (chỉ dùng "
        "ID) và Two-Tower đa đặc trưng (kết hợp nhân khẩu học người dùng cùng 19 thể loại phim), đi kèm bộ kiểm "
        "thử đơn vị tự động (Unit Tests) và chỉ mục phục vụ thời gian thực BruteForce SavedModel."
    )
    add_bullet(
        doc,
        "Mục tiêu định lượng: ",
        "Mô hình đề xuất phải vượt trội rõ rệt và ổn định qua 5 hạt giống ngẫu nhiên độc lập (5 seeds) so với "
        "cả Popularity Baseline lẫn cấu hình TFRS gốc trên độ đo chuẩn FactorizedTopK (đạt Top-10 > 5,3%, "
        "Top-100 > 36%) cũng như bộ độ đo thực tế đã lọc phim đã xem (đạt HitRate@10 > 84%, tăng trên 50% về "
        "Recall@10 và NDCG@10 so với Popularity Baseline), đồng thời duy trì kiến trúc gọn nhẹ dưới 100.000 "
        "tham số với độ trễ truy vấn trực tuyến dưới 5 mili-giây trên CPU."
    )

    add_h2(doc, "1.3. Phạm vi nghiên cứu")
    add_bullet(
        doc,
        "Phạm vi dữ liệu: ",
        "Tập trung khảo sát, tiền xử lý và huấn luyện trên bộ dữ liệu chuẩn học thuật MovieLens 100K của "
        "GroupLens Research (gồm 100.000 lượt đánh giá của 943 người dùng trên 1.682 bộ phim và 19 nhãn thể "
        "loại), không mở rộng sang dữ liệu hình ảnh poster hay luồng video thô."
    )
    add_bullet(
        doc,
        "Phạm vi bài toán và mô hình: ",
        "Tập trung giải quyết sâu Giai đoạn 1 – Tác vụ Truy xuất ứng viên (Retrieval Task) trên phản hồi ngầm "
        "định theo đúng định hướng đề tài đã đăng ký. Nhóm tự thiết kế và huấn luyện từ đầu các kiến trúc mạng "
        "Hai tháp trên TFRS (không sử dụng trọng số tiền huấn luyện bên ngoài), thực hiện nghiên cứu cắt bỏ "
        "(Ablation Study) 5 cấp độ và khảo sát chiều nhúng d ∈ {8, 16, 32, 64, 128}."
    )
    add_bullet(
        doc,
        "Công cụ và môi trường triển khai: ",
        "Ngôn ngữ Python 3.11, framework TensorFlow 2.15.1 và TensorFlow Recommenders 0.7.3, kết hợp NumPy, "
        "Pandas, Scikit-learn và Matplotlib; phát triển trên VS Code và tương thích trực tiếp với Google Colab."
    )
    add_bullet(
        doc,
        "Sản phẩm đầu ra: ",
        "Chương trình điều khiển dòng lệnh (CLI) đầy đủ 6 chức năng, gói chỉ mục BruteForce SavedModel phục vụ "
        "gợi ý thời gian thực, 3 Jupyter/Colab Notebooks (huấn luyện, thực nghiệm Ablation và Demo vấn đáp) "
        "cùng bộ 10 kịch bản kiểm thử tự động."
    )

    add_h2(doc, "1.4. Tổng quan bộ dữ liệu MovieLens 100K")
    add_para(
        doc,
        "MovieLens 100K là bộ dữ liệu tham chiếu kinh điển nhất trong cộng đồng nghiên cứu Hệ thống gợi ý, do "
        "nhóm nghiên cứu GroupLens (Đại học Minnesota, Hoa Kỳ) thu thập từ nền tảng web MovieLens và công bố "
        "rộng rãi cho mục đích nghiên cứu khoa học. Bộ dữ liệu bao gồm chính xác 100.000 lượt đánh giá theo "
        "thang điểm nguyên từ 1 đến 5 sao của 943 người dùng dành cho 1.682 bộ phim, trong đó mỗi người dùng "
        "đã được sàng lọc để đảm bảo có tối thiểu 20 lượt đánh giá."
    )
    add_para(
        doc,
        "Khác với các tập dữ liệu ma trận thuần túy chỉ chứa bộ ba (người dùng, vật phẩm, điểm số), MovieLens "
        "100K cung cấp lược đồ quan hệ ba bảng hoàn chỉnh gồm thông tin tương tác (u.data), thông tin nhân khẩu "
        "học người dùng (u.user: tuổi, giới tính, nghề nghiệp, mã bưu chính) và siêu dữ liệu nội dung phim "
        "(u.item: tiêu đề kèm năm phát hành, đường dẫn IMDb và 19 cột nhị phân biểu diễn đa thể loại) như minh "
        "họa trực quan trên Hình 1.1. Danh sách toàn bộ 19 lớp nhãn thể loại điện ảnh trong bộ dữ liệu cùng số "
        "lượng phim tương ứng được thống kê tại Bảng 1.1 (phân tích thống kê chuyên sâu sẽ được trình bày chi "
        "tiết tại Chương 3)."
    )

    add_figure(
        doc,
        fig_dir / "fig_ch1_dataset_schema.png",
        "Hình 1.1: Lược đồ liên kết ba bảng dữ liệu chính và mẫu bản ghi thực tế trong bộ dữ liệu MovieLens 100K",
        width_cm=14.0,
    )

    gc = eda["genre_counts"]
    genre_notes = {
        "unknown": "Phim thiếu nhãn thể loại gốc (rất hiếm)",
        "Action": "Phim hành động, phiêu lưu kịch tính – nhóm phổ biến cao",
        "Adventure": "Phim phiêu lưu mạo hiểm, thường đồng xuất hiện với Action/Sci-Fi",
        "Animation": "Phim hoạt hình, thường gắn liền với nhóm Children's",
        "Children's": "Phim thiếu nhi & gia đình, phân cụm thị hiếu rất đặc trưng",
        "Comedy": "Phim hài kịch – nhóm lớn thứ hai toàn bộ kho phim",
        "Crime": "Phim hình sự, tội phạm, thường đi kèm Drama hoặc Thriller",
        "Documentary": "Phim tài liệu thực tế, đối tượng khán giả chuyên biệt",
        "Drama": "Phim chính kịch tâm lý – chiếm tỉ trọng lớn nhất (43,1% kho phim)",
        "Fantasy": "Phim giả tưởng thần thoại, quy mô mẫu nhỏ nhất trong các thể loại chính",
        "Film-Noir": "Phim đen cổ điển mang phong cách nghệ thuật đặc thù",
        "Horror": "Phim kinh dị, tạo thành cụm khán giả riêng biệt rõ nét trên t-SNE",
        "Musical": "Phim ca nhạc vũ đạo, thường kết hợp với Romance hoặc Children's",
        "Mystery": "Phim trinh thám bí ẩn, thường đồng xuất hiện với Thriller",
        "Romance": "Phim tình cảm lãng mạn, kết hợp mạnh với Drama và Comedy",
        "Sci-Fi": "Phim khoa học viễn tưởng (Star Wars, Contact...) – lượng lượt xem rất lớn",
        "Thriller": "Phim giật gân hồi hộp – nhóm lớn thứ tư trong kho dữ liệu",
        "War": "Phim đề tài chiến tranh lịch sử",
        "Western": "Phim cao bồi viễn Tây Hoa Kỳ",
    }
    g_rows = [
        [str(idx), g_name, str(gc[g_name]), f"{gc[g_name] / eda['n_items'] * 100:.2f}%", genre_notes[g_name]]
        for idx, g_name in enumerate(gc.keys())
    ]
    add_styled_table(
        doc,
        headers=["Mã", "Tên thể loại", "Số phim", "Tỉ lệ kho", "Đặc điểm phân bố & Ghi chú"],
        rows=g_rows,
        caption_text="Bảng 1.1: Danh sách 19 nhãn thể loại điện ảnh trong bộ dữ liệu MovieLens 100K (một phim có thể thuộc nhiều thể loại)",
        col_widths_cm=[1.1, 2.7, 1.7, 1.9, 8.1],
        alignments=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
                    WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=10.2,
    )


def build_chapter2_theory(doc, fig_dir):
    """CHƯƠNG 2: CƠ SỞ LÝ THUYẾT."""
    add_chapter(doc, "CHƯƠNG 2: CƠ SỞ LÝ THUYẾT", page_break=True)

    # ---------------- 2.1 ----------------
    add_h2(doc, "2.1. Tổng quan hệ thống gợi ý và kiến trúc hai giai đoạn (Retrieval & Ranking)")
    add_para(
        doc,
        "Về mặt toán học, bài toán gợi ý được định nghĩa trên hai tập thực thể hữu hạn: tập người dùng "
        "U = {u_1, u_2, ..., u_|U|} và tập mục nội dung (bộ phim) I = {i_1, i_2, ..., i_|I|}. Lịch sử tương tác "
        "giữa người dùng và phim tạo thành một ma trận R có kích thước |U| × |I|. Tùy thuộc vào bản chất dữ "
        "liệu thu thập, hệ thống gợi ý làm việc với hai nguồn tín hiệu:"
    )
    add_bullet(
        doc,
        "Phản hồi tường minh (Explicit Feedback): ",
        "Là điểm số định lượng do người dùng trực tiếp chấm (ví dụ r_ui ∈ {1, 2, 3, 4, 5} sao). Tín hiệu này "
        "thể hiện rõ mức độ hài lòng nhưng rất khan hiếm vì phần lớn khán giả xem phim mà không để lại điểm số."
    )
    add_bullet(
        doc,
        "Phản hồi ngầm định (Implicit Feedback): ",
        "Ghi nhận hành vi tương tác quan sát được như việc người dùng chọn xem, nhấp chuột hoặc dành thời gian "
        "đánh giá một bộ phim. Theo tài liệu chuẩn của TensorFlow Recommenders (Kula & Chen, 2020) và Hu et al. "
        "(2008), trong bài toán truy xuất ứng viên (Retrieval), mỗi sự kiện tương tác (u, i) xuất hiện trong "
        "nhật ký được mã hóa thành một quan sát dương y_ui = 1. Mục tiêu của mô hình không phải đoán điểm sao "
        "lẻ, mà là học hàm chấm điểm mức độ phù hợp s(u, i) : U × I → R sao cho các bộ phim người dùng thực sự "
        "quan tâm được xếp hạng cao nhất trong toàn bộ kho danh mục I."
    )
    add_para(
        doc,
        "Khi kho phim I có quy mô lớn từ hàng nghìn đến hàng triệu tác phẩm, việc sử dụng một mạng nơ-ron sâu "
        "nặng nề nhận đồng thời cặp (u, i) để chấm điểm tuần tự toàn bộ |I| ứng viên cho mỗi yêu cầu trực "
        "tuyến đòi hỏi độ phức tạp O(|I| · C_net), gây độ trễ hàng giây đến hàng chục giây. Do đó, kiến trúc "
        "công nghiệp tiêu chuẩn (Covington et al., 2016) chia hệ thống thành hai giai đoạn nối tiếp như minh "
        "họa tại Hình 2.1 và đối sánh tại Bảng 2.1:"
    )

    add_figure(
        doc,
        fig_dir / "diag_two_stage_recsys.png",
        "Hình 2.1: Sơ đồ pipeline tổng quát của hệ thống gợi ý hiện đại gồm giai đoạn Truy xuất và giai đoạn Xếp hạng",
        width_cm=14.0,
    )

    add_styled_table(
        doc,
        headers=["Tiêu chí kỹ thuật", "Giai đoạn 1: Truy xuất (Retrieval)", "Giai đoạn 2: Xếp hạng (Ranking)"],
        rows=[
            ["Vai trò hệ thống", "Lọc nhanh tập con M ứng viên tiềm năng (M = 10..100) từ toàn bộ kho N mục", "Chấm điểm tinh chỉnh và sắp xếp thứ tự hiển thị cuối cùng trên tập M ứng viên"],
            ["Không gian đầu vào", "Toàn bộ danh mục hệ thống (N = 1.682 phim đến hàng triệu mục)", "Tập nhỏ M ứng viên đã được giai đoạn Truy xuất tuyển chọn"],
            ["Kiến trúc mô hình", "Mạng Hai tháp tách rời (Two-Tower Embeddings) + Tích vô hướng", "Mạng tương tác chéo đặc trưng (Deep & Cross Network, Wide & Deep)"],
            ["Hàm mất mát chuẩn", "In-Batch Softmax Cross-Entropy (kèm hiệu chỉnh thiên lệch Log-Q)", "Mean Squared Error (MSE) cho điểm sao hoặc Binary Cross-Entropy"],
            ["Độ đo đánh giá", "FactorizedTopK, HitRate@K, Recall@K, NDCG@K, Coverage@K", "RMSE, MAE hoặc NDCG@K trên danh sách rút gọn"],
        ],
        caption_text="Bảng 2.1: So sánh đặc điểm kỹ thuật giữa giai đoạn Truy xuất ứng viên và giai đoạn Xếp hạng",
        col_widths_cm=[3.4, 6.1, 6.0],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
        font_pt=10.8,
    )

    # ---------------- 2.2 ----------------
    add_h2(doc, "2.2. Các phương pháp gợi ý truyền thống – Mô hình cơ sở (Baselines)")
    add_h3(doc, "2.2.1. Mô hình dựa trên độ phổ biến (Popularity Baseline) và mốc ngẫu nhiên")
    add_para(
        doc,
        "Trong nghiên cứu hệ thống gợi ý, hai mô hình không học sâu luôn được sử dụng làm mốc đối chứng cơ sở "
        "(baselines) là gợi ý ngẫu nhiên (Random Baseline) và gợi ý theo độ phổ biến toàn cục (Popularity "
        "Baseline). Với mô hình ngẫu nhiên, mỗi bộ phim i được gán điểm ngẫu nhiên phân bố đều trên khoảng "
        "(0, 1). Khi chọn Top-K bộ phim từ kho gồm |I| bộ phim mà không lọc mục đã xem, độ chính xác kỳ vọng "
        "lý thuyết tỉ lệ tuyến tính với K:"
    )
    add_omml_equation(
        doc,
        mt("E") + mdelim(msub(mt("Top-K Accuracy"), mt("rand")), "[", "]") + mt(" = ") + mfrac(mr("K"), mdelim(mr("I"), "|", "|")),
        "2.1",
    )
    add_para(
        doc,
        "Với mô hình Popularity Baseline, điểm số của mỗi bộ phim i được xác định bằng tổng số lượt tương tác "
        "của bộ phim đó trong tập huấn luyện D_train, áp dụng như nhau cho tất cả người dùng u ∈ U:"
    )
    add_omml_equation(
        doc,
        msub(mr("s"), mt("pop")) + mdelim(mr("u") + mt(", ") + mr("i")) + mt(" = ")
        + mnary("∑", mdelim(msup(mr("u"), mt("'")) + mt(", ") + msup(mr("i"), mt("'"))) + mt("∈") + msub(mr("D"), mt("train")), "",
                mt("𝕀") + mdelim(msup(mr("i"), mt("'")) + mt(" = ") + mr("i"))),
        "2.2",
    )
    add_para(
        doc,
        "Trong đó 𝕀(·) là hàm chỉ thị nhận giá trị 1 nếu điều kiện bên trong đúng và 0 nếu ngược lại. Nhờ quy "
        "luật hiệu ứng đám đông trong điện ảnh (các phim kinh điển như Star Wars hay Fargo thu hút lượng lớn "
        "người xem), Popularity Baseline là một mốc đối chứng rất mạnh về mặt thống kê trung bình, nhưng có "
        "nhược điểm chí tử là độ cá nhân hóa bằng không và bỏ rơi hoàn toàn các bộ phim không phải bom tấn."
    )

    add_h3(doc, "2.2.2. Lọc cộng tác và Phân rã ma trận nhân tử ẩn (Matrix Factorization - MF)")
    add_para(
        doc,
        "Lọc cộng tác (Collaborative Filtering – CF) khắc phục tính phi cá nhân hóa bằng cách khai thác sự "
        "tương đồng hành vi giữa các người dùng hoặc giữa các bộ phim. Phương pháp kinh điển và thành công "
        "nhất của lọc cộng tác dựa trên mô hình là Phân rã ma trận (Matrix Factorization – MF, Koren et al., "
        "2009). Ý tưởng cốt lõi của MF là xấp xỉ ma trận tương tác thưa R ∈ R^{|U| × |I|} bằng tích của hai ma "
        "trận hạng thấp dày đặc: ma trận nhân tử người dùng P ∈ R^{|U| × d} và ma trận nhân tử phim Q ∈ R^{|I| × d} "
        "với số chiều ẩn d << min(|U|, |I|), như minh họa trực quan bằng ví dụ số trên Hình 2.2."
    )

    add_figure(
        doc,
        fig_dir / "fig_ch2_mf_concept.png",
        "Hình 2.2: Minh họa trực quan phép Phân rã ma trận tương tác thưa thành hai ma trận nhân tử ẩn và phép tính tích vô hướng",
        width_cm=14.0,
    )

    add_para(
        doc,
        "Khi đó, mức độ phù hợp dự đoán giữa người dùng u (tương ứng vector hàng p_u ∈ R^d) và bộ phim i "
        "(tương ứng vector hàng q_i ∈ R^d) được tính bằng tích vô hướng trong không gian nhân tử ẩn d chiều:"
    )
    add_omml_equation(
        doc,
        msub(mr("s"), mt("MF")) + mdelim(mr("u") + mt(", ") + mr("i")) + mt(" = ")
        + mdelim(msub(mr("p"), mr("u")) + mt(", ") + msub(mr("q"), mr("i")), "⟨", "⟩")
        + mt(" = ") + msubsup(mr("p"), mr("u"), mt("T")) + msub(mr("q"), mr("i"))
        + mt(" = ") + mnary("∑", mr("l") + mt("=1"), mr("d"),
                            msub(mr("p"), mr("u,l")) + mt("·") + msub(mr("q"), mr("i,l"))),
        "2.3",
    )
    add_para(
        doc,
        "Mỗi chiều l ∈ {1, ..., d} tự động học một khía cạnh ngữ nghĩa tiềm ẩn từ dữ liệu (chẳng hạn mức độ "
        "hành động – viễn tưởng, yếu tố hài hước gia đình hay nhịp phim tâm lý trầm lắng) mà không cần con "
        "người gán nhãn thủ công. Tuy nhiên, MF truyền thống tối ưu sai số bình phương điểm sao chỉ trên tập "
        "các ô đã biết nên không tối ưu trực tiếp thứ tự xếp hạng Top-K trên toàn kho (Cremonesi et al., 2010), "
        "đồng thời không thể tích hợp linh hoạt các đặc trưng phụ phi tuyến qua mạng nơ-ron."
    )

    # ---------------- 2.3 ----------------
    add_h2(doc, "2.3. Biểu diễn Vector nhúng (Embedding) và Kiến trúc mạng Hai tháp (Two-Tower)")
    add_h3(doc, "2.3.1. Cơ chế từ điển StringLookup và tầng nhúng Embedding Layer")
    add_para(
        doc,
        "Mạng nơ-ron học sâu làm việc trên các tensor số thực liên tục, trong khi định danh người dùng "
        "(user_id) và định danh bộ phim (item_id) là các biến phân loại rời rạc (categorical identifiers). Nếu "
        "biểu diễn mỗi bộ phim trong 1.682 phim bằng một vector one-hot 1.682 chiều, vector này vừa tốn bộ nhớ "
        "vừa có tích vô hướng bằng 0 giữa mọi cặp phim khác nhau. Tầng nhúng (Embedding Layer) giải quyết vấn "
        "đề này thông qua chuỗi hai phép biến đổi liên tiếp như minh họa chi tiết trên Hình 2.3:"
    )

    add_figure(
        doc,
        fig_dir / "fig_ch2_embedding_lookup.png",
        "Hình 2.3: Cơ chế ánh xạ chuỗi định danh qua tầng StringLookup (dự phòng chỉ số 0 cho OOV) và tra cứu ma trận Embedding",
        width_cm=14.0,
    )

    add_para(
        doc,
        "Cụ thể, với tập từ vựng V gồm |V| chuỗi định danh duy nhất thu thập từ tập huấn luyện, tầng "
        "tf.keras.layers.StringLookup(vocabulary=V, mask_token=None) ánh xạ mỗi chuỗi hợp lệ x ∈ V sang một số "
        "nguyên dương k ∈ {1, 2, ..., |V|}, đồng thời dành riêng chỉ số k = 0 cho mọi giá trị lạ chưa từng gặp "
        "(Out-Of-Vocabulary – OOV). Tiếp theo, tầng tf.keras.layers.Embedding(|V| + 1, d) khởi tạo ma trận tham "
        "số E ∈ R^{(|V|+1) × d} và trích xuất trực tiếp vector hàng thứ k:"
    )
    add_omml_equation(
        doc,
        mt("Emb") + mdelim(mr("x")) + mt(" = ") + msubsup(mr("e"), mr("k"), mt("T")) + mr("E")
        + mt(" = ") + mr("E") + mdelim(mt("Lookup") + mdelim(mr("x")) + mt(", :"), "[", "]")
        + mt(" ∈ ") + msup(mt("ℝ"), mr("d")),
        "2.4",
    )
    add_para(
        doc,
        "Về bản chất giải tích, phép tra cứu dòng thứ k hoàn toàn tương đương với phép nhân vector one-hot e_k "
        "với ma trận trọng số E nhưng có độ phức tạp thời gian chỉ O(1) thay vì O(|V| · d). Toàn bộ các vector "
        "hàng của E là tham số khả vi, được cập nhật tự động qua lan truyền ngược để gom nhóm các thực thể có "
        "cùng khuôn mẫu tương tác lại gần nhau trong không gian R^d."
    )

    add_h3(doc, "2.3.2. Kiến trúc mạng Hai tháp: Tháp truy vấn (User Tower) và Tháp ứng viên (Movie Tower)")
    add_para(
        doc,
        "Kiến trúc mạng Hai tháp (Two-Tower Neural Network, Yi et al., 2019) tổng quát hóa Phân rã ma trận lên "
        "không gian học sâu bằng cách xây dựng hai mạng nơ-ron biểu diễn độc lập như thể hiện trên Hình 2.4: "
        "Tháp truy vấn người dùng ψ_U(x_u; θ_U) ánh xạ đặc trưng người dùng x_u thành vector nhúng u ∈ R^d, và "
        "Tháp ứng viên phim ψ_I(x_i; θ_I) ánh xạ đặc trưng bộ phim x_i thành vector nhúng v ∈ R^d."
    )

    add_figure(
        doc,
        fig_dir / "diag_two_tower_arch.png",
        "Hình 2.4: Kiến trúc chi tiết mạng Hai tháp (User Tower & Movie Tower) tích hợp hiệu chỉnh Log-Q trên TFRS",
        width_cm=14.2,
    )

    add_para(
        doc,
        "Điểm tương đồng truy xuất giữa người dùng u và bộ phim i được tính bằng tích vô hướng của hai đầu ra "
        "(Công thức 2.5), trong khi để phân tích lân cận ngữ nghĩa thuần túy giữa hai bộ phim (item-to-item "
        "similarity) không phụ thuộc độ lớn chuẩn vector, ta sử dụng độ tương đồng góc Cosine (Công thức 2.6):"
    )
    add_omml_equation(
        doc,
        mr("s") + mdelim(mr("u") + mt(", ") + mr("i")) + mt(" = ")
        + mdelim(msub(mr("ψ"), mr("U")) + mdelim(msub(mr("x"), mr("u"))) + mt(", ")
                 + msub(mr("ψ"), mr("I")) + mdelim(msub(mr("x"), mr("i"))), "⟨", "⟩")
        + mt(" = ") + msup(mr("u"), mt("T")) + mr("v"),
        "2.5",
    )
    add_omml_equation(
        doc,
        mt("cos") + mdelim(msub(mr("v"), mr("i")) + mt(", ") + msub(mr("v"), mr("j")))
        + mt(" = ") + mfrac(
            msubsup(mr("v"), mr("i"), mt("T")) + msub(mr("v"), mr("j")),
            msub(mdelim(msub(mr("v"), mr("i")), "‖", "‖"), mt("2")) + mt(" · ")
            + msub(mdelim(msub(mr("v"), mr("j")), "‖", "‖"), mt("2")),
        ),
        "2.6",
    )

    add_h3(doc, "2.3.3. Tầng kết nối đầy đủ (Dense), hàm kích hoạt ReLU và ghép nối đa đặc trưng")
    add_para(
        doc,
        "Khi mở rộng mỗi tháp để tích hợp thêm đặc trưng phụ (Side Features) như tuổi, giới tính, nghề nghiệp "
        "của người dùng và 19 thể loại của bộ phim, các vector nhúng thành phần sẽ được ghép nối (concatenate) "
        "rồi đưa qua các tầng kết nối đầy đủ (Fully Connected / Dense Layer) kèm hàm kích hoạt phi tuyến. "
        "Hình 2.5 đối sánh ba hàm kích hoạt kinh điển trong mạng nơ-ron học sâu:"
    )

    add_figure(
        doc,
        fig_dir / "fig_ch2_activations.png",
        "Hình 2.5: So sánh dạng đường cong của các hàm kích hoạt phi tuyến ReLU, Sigmoid và Tanh",
        width_cm=12.6,
    )

    add_para(
        doc,
        "Khác với hàm Sigmoid σ(x) = 1/(1 + e^{-x}) và Tanh dễ rơi vào vùng bão hòa đạo hàm bằng 0 khi |x| lớn "
        "(hiện tượng triệt tiêu đạo hàm – vanishing gradient), hàm ReLU (Rectified Linear Unit) định nghĩa bởi "
        "f(x) = max(0, x) có đạo hàm bằng 1 trên toàn miền dương, tính toán cực nhẹ và tạo tính thưa tự nhiên "
        "cho biểu diễn tổ hợp 19 thể loại phim. Đặc biệt, ở tầng Dense cuối cùng của mỗi tháp trước khi nhân "
        "tích vô hướng, mô hình giữ nguyên đầu ra tuyến tính (không áp dụng ReLU) để các tọa độ của u và v tự "
        "do nhận cả dấu âm lẫn dấu dương trên toàn bộ không gian R^d."
    )

    # ---------------- 2.4 ----------------
    add_h2(doc, "2.4. Thư viện TensorFlow Recommenders (TFRS) và cơ chế truy xuất ứng viên")
    add_h3(doc, "2.4.1. Kiến trúc phân tầng của thư viện TensorFlow Recommenders")
    add_para(
        doc,
        "TensorFlow Recommenders (TFRS) là thư viện chuyên dụng chính thức xây dựng trên TensorFlow 2.x và "
        "Keras, cung cấp bốn thành phần trừu tượng hóa chuẩn hóa toàn bộ quy trình xây dựng hệ khuyến nghị: "
        "(1) Lớp cơ sở tfrs.Model cho phép định nghĩa logic huấn luyện gọn nhẹ qua phương thức compute_loss; "
        "(2) Mô-đun tfrs.tasks.Retrieval đóng gói hàm mất mát Softmax lấy mẫu âm trong lô; (3) Độ đo toàn kho "
        "tfrs.metrics.FactorizedTopK đánh giá chính xác khả năng thu hồi trên toàn bộ tập phim; và (4) Các tầng "
        "lập chỉ mục tfrs.layers.factorized_top_k (BruteForce và ScaNN) phục vụ xuất mô hình triển khai."
    )

    add_h3(doc, "2.4.2. Cơ chế lấy mẫu âm trong lô (In-Batch Negatives) và va chạm âm giả")
    add_para(
        doc,
        "Trong một lô huấn luyện gồm B cặp tương tác dương {(u_1, v_1), ..., (u_B, v_B)}, thay vì phải duyệt "
        "toàn bộ 1.682 phim làm mẫu âm cho từng người dùng, TFRS tính tích ma trận S = U · V^T ∈ R^{B × B} "
        "như minh họa trên Hình 2.6. Trên hàng thứ m của ma trận S, phần tử đường chéo S_{m,m} là điểm của bộ "
        "phim dương v_m mà người dùng u_m thực sự đã xem, còn B − 1 phần tử ngoài đường chéo S_{m,n} (n ≠ m) "
        "tận dụng chính các bộ phim của người dùng khác trong cùng lô làm mẫu âm (In-Batch Negatives)."
    )

    add_figure(
        doc,
        fig_dir / "fig_ch2_inbatch_matrix.png",
        "Hình 2.6: Cơ chế tạo ma trận điểm tương đồng B × B với mẫu âm trong lô và hiện tượng va chạm âm giả (Accidental Hits)",
        width_cm=13.8,
    )

    add_para(
        doc,
        "Tuy nhiên, như thể hiện trực quan ở các ô màu đỏ trên Hình 2.6, cơ chế In-Batch Negatives phát sinh "
        "hai vấn đề toán học bắt buộc phải xử lý khi thiết kế hệ thống chất lượng cao (sẽ được nhóm giải quyết "
        "bằng công thức hiệu chỉnh cụ thể tại Chương 4): (1) Phim phổ biến xuất hiện dày đặc trong lô nên bị "
        "ép điểm xuống quá mức với tư cách mẫu âm (thiên lệch tần suất lấy mẫu q(v)); và (2) Nhiều người dùng "
        "trong cùng một lô có thể cùng xem chung một bộ phim (ví dụ u_1 và u_4 cùng xem Phim #50), tạo ra các "
        "va chạm âm giả (Accidental Hits) tự triệt tiêu gradient của cặp dương nếu không được lọc bỏ."
    )

    add_h3(doc, "2.4.3. Chỉ mục phục vụ truy xuất BruteForce và Lân cận gần nhất xấp xỉ (ScaNN)")
    add_para(
        doc,
        "Sau khi huấn luyện hoàn tất hai tháp, toàn bộ |I| vector phim v_i = ψ_I(x_i) được tính sẵn một lần "
        "duy nhất và đóng gói cùng Tháp người dùng vào tầng chỉ mục truy xuất. TFRS hỗ trợ hai chế độ lập chỉ "
        "mục có cùng giao diện SavedModel được đối sánh tổng hợp cùng các họ mô hình tại Bảng 2.2: tầng "
        "BruteForce thực hiện phép nhân ma trận chính xác 100% (rất tối ưu cho kho vài nghìn đến vài chục "
        "nghìn mục như MovieLens 100K với độ trễ dưới 1 ms), trong khi tầng ScaNN (Guo et al., ICML 2020) phân "
        "hoạch cây lượng tử hóa vector dị hướng để phục vụ kho hàng chục triệu mục ở tốc độ dưới tuyến tính."
    )

    add_styled_table(
        doc,
        headers=["Phương pháp / Cơ chế", "Cá nhân hóa", "Mở rộng đặc trưng phụ", "Khử thiên lệch đuôi dài", "Độ phức tạp truy vấn"],
        rows=[
            ["Popularity Baseline", "Không", "Không", "Không (chỉ gợi ý phim đầu bảng)", "O(1) – danh sách tĩnh"],
            ["Matrix Factorization (MSE)", "Có", "Hạn chế", "Không tối ưu phân phối Top-K", "O(d · |I|)"],
            ["Two-Tower TFRS gốc", "Có", "Có", "Chưa hiệu chỉnh (phạt quá mức phim phổ biến)", "O(d · |I|) / O(d · log|I|)"],
            ["**Two-Tower đề xuất (Log-Q)**", "**Có (sâu)**", "**Có (User + 19 Genres)**", "**Có (Log-Q + Loại Accidental Hits)**", "**~0,33 ms (BruteForce SavedModel)**"],
        ],
        caption_text="Bảng 2.2: Tổng hợp so sánh các phương pháp gợi ý và cơ chế phục vụ truy xuất trong đề tài",
        col_widths_cm=[3.8, 2.1, 3.0, 3.8, 2.8],
        alignments=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER,
                    WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER],
        font_pt=10.2,
    )
