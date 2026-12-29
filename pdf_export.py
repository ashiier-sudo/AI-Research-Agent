"""Turns a Markdown report into a PDF file."""

import unicodedata

import pymupdf
from markdown_it import MarkdownIt

# Colors and text sizes for the PDF. They match the web page.
CSS = """
body { font-family: sans-serif; font-size: 10.5pt; line-height: 1.5; color: #1E2421; }
h1 { font-family: serif; font-size: 23pt; line-height: 1.2; margin-bottom: 14pt; }
h2 { font-family: serif; font-size: 15pt; color: #1F5C4A; margin-top: 16pt; margin-bottom: 5pt; }
h3 { font-family: serif; font-size: 12pt; margin-top: 10pt; margin-bottom: 4pt; }
p { margin-top: 0; margin-bottom: 7pt; }
li { margin-bottom: 4pt; }
a { color: #1F5C4A; }
th, td { border: 1px solid #DAD7CB; padding: 5pt; text-align: left; }
"""


def is_right_to_left(text):
    """True for languages such as Urdu and Arabic."""
    directions = [unicodedata.bidirectional(letter) for letter in text]
    return directions.count("AL") + directions.count("R") > directions.count("L")


def make_pdf(markdown_text):
    """Return the report as PDF bytes, ready for a download button."""
    # Step 1: Markdown to HTML. HTML written inside the report is shown as plain text.
    converter = MarkdownIt("commonmark", {"html": False}).enable("table")
    html = converter.render(markdown_text)
    if is_right_to_left(markdown_text):
        # The PDF library mirrors the page here, so "left" puts text on the right.
        # It leaves list dots on the wrong side, so we write our own dots.
        html = html.replace("<li>\n<p>", "<li><p>• ").replace("<li>", "<li>• ")
        html = html.replace("<li>• <p>", "<li><p>")
        html = html.replace("<li>", '<li style="list-style-type: none">')
        html = f'<div dir="rtl" style="text-align: left">{html}</div>'

    # Step 2: HTML to A4 pages with a margin on every side.
    page_size = pymupdf.paper_rect("a4")
    text_area = page_size + (56, 56, -56, -64)

    def next_page(page_number, filled):
        return page_size, text_area, None

    story = pymupdf.Story(html=html, user_css=CSS)
    pdf = story.write_with_links(next_page)

    # Step 3: page numbers.
    for number, page in enumerate(pdf, start=1):
        footer = pymupdf.Rect(56, page_size.height - 46, page_size.width - 56, page_size.height - 26)
        page.insert_textbox(
            footer, f"Page {number} of {len(pdf)}", fontsize=8.5, color=(0.4, 0.43, 0.41), align=1
        )

    return pdf.tobytes(garbage=3, deflate=True)
