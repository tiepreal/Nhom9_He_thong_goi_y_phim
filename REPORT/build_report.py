"""Trình biên dịch tự động Báo cáo Bài tập lớn định dạng Word (.docx) theo đúng mẫu HaUI.

Đầu ra: REPORT/9- Hệ thống gợi ý phim.docx
(Tuân thủ quy định đặt tên: <Số NHÓM>- <Tên đề tài phần thực hành>)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from REPORT.chapter1 import build_chapter1, build_cover_pages, build_frontmatter  # noqa: E402
from REPORT.chapter2 import build_appendices_and_references, build_chapter2  # noqa: E402
from REPORT.docx_helpers import create_haui_document  # noqa: E402


def main():
    log_dir = ROOT / "outputs" / "logs"
    fig_dir = ROOT / "outputs" / "figures"
    report_dir = ROOT / "REPORT"
    logo_path = report_dir / "assets" / "haui_logo.jpg"

    eda = json.loads((log_dir / "eda_stats.json").read_text(encoding="utf-8"))
    results = json.loads((log_dir / "results.json").read_text(encoding="utf-8"))
    extras = json.loads((log_dir / "extras.json").read_text(encoding="utf-8"))

    doc = create_haui_document()
    build_cover_pages(doc, logo_path)
    build_frontmatter(doc)
    build_chapter1(doc, fig_dir)
    build_chapter2(doc, fig_dir, eda, results, extras)
    build_appendices_and_references(doc, eda, results)

    out_path = report_dir / "9- Hệ thống gợi ý phim.docx"
    doc.save(str(out_path))
    print("Đã xuất báo cáo Word thành công:", out_path)


if __name__ == "__main__":
    main()
