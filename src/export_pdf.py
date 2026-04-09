import os
from weasyprint import HTML

HTML_PATH = "reports/output/report.html"
PDF_PATH = "reports/output/report.pdf"


def main():
    if not os.path.exists(HTML_PATH):
        raise FileNotFoundError(f"Missing HTML report: {HTML_PATH}")

    HTML(HTML_PATH).write_pdf(PDF_PATH)
    print(f"PDF exported successfully: {PDF_PATH}")


if __name__ == "__main__":
    main()