"""Trình biên dịch tự động Báo cáo Bài tập lớn 6 Chương định dạng Word (.docx)
theo đúng mẫu báo cáo BTL Học phần Trí tuệ nhân tạo (IT6094 - Khoa CNTT&TT, HaUI).

Đầu ra: REPORT/9- Hệ thống gợi ý phim.docx
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from REPORT.docx_helpers import create_haui_document  # noqa: E402
from REPORT.part1_intro_theory import (  # noqa: E402
    build_chapter1_intro,
    build_chapter2_theory,
    build_cover_and_frontmatter,
)
from REPORT.part2_data_system import (  # noqa: E402
    build_chapter3_data,
    build_chapter4_system,
)
from REPORT.part3_exp_concl_app import (  # noqa: E402
    build_chapter5_experiments,
    build_chapter6_and_backmatter,
)


def main():
    log_dir = ROOT / "outputs" / "logs"
    fig_dir = ROOT / "outputs" / "figures"
    ml_dir = ROOT / "data" / "ml-100k"
    report_dir = ROOT / "REPORT"
    banner_path = report_dir / "assets" / "haui_sict_banner.png"

    eda = json.loads((log_dir / "eda_stats.json").read_text(encoding="utf-8"))
    results = json.loads((log_dir / "results.json").read_text(encoding="utf-8"))
    extras = json.loads((log_dir / "extras.json").read_text(encoding="utf-8"))

    doc = create_haui_document()
    build_cover_and_frontmatter(doc, banner_path)
    build_chapter1_intro(doc, fig_dir, eda)
    build_chapter2_theory(doc, fig_dir)
    build_chapter3_data(doc, fig_dir, ml_dir, eda)
    build_chapter4_system(doc, fig_dir, results)
    build_chapter5_experiments(doc, fig_dir, results, extras)
    build_chapter6_and_backmatter(doc)

    out_path = report_dir / "9- Hệ thống gợi ý phim.docx"
    doc.save(str(out_path))
    print("Đã xuất báo cáo Word 6 chương thành công:", out_path)


if __name__ == "__main__":
    main()
