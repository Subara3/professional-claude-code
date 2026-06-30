#!/usr/bin/env python3
"""主要AIモデルの比較スライドを作る。

- ai_compare.pptx … python-pptx で作る、実物のスライド（PowerPoint で開ける）
- ai_slides.png   … 本に載せるためのプレビュー画像（3枚を1枚にまとめたもの）

料金は2026年6月時点の例（100万トークンあたり・USD）。
"""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from PIL import Image, ImageDraw, ImageFont

TITLE = "主要AIモデル 料金・特徴の比較"
SUBTITLE = "社内共有用 / 2026年6月時点・100万トークンあたり(USD)"

# (モデル, 入力, 出力, 向いている用途)
ROWS = [
    ("DeepSeek V4 Flash", "$0.14", "$0.28", "量をこなす単純作業"),
    ("Claude Haiku 4.5", "$1", "$5", "高速・大量の処理"),
    ("GPT-5.3-Codex", "$1.75", "$14", "コーディング"),
    ("Gemini 3.1 Pro", "$2", "$12", "長い文章・画像も扱う"),
    ("Claude Sonnet 4.6", "$3", "$15", "ふだん使いの主力"),
    ("Claude Opus 4.8", "$5", "$25", "いちばん難しい作業"),
]
COLS = ["モデル", "入力", "出力", "向いている用途"]
CONCLUSION = [
    ("とにかく安く、大量に", "DeepSeek V4 Flash"),
    ("ふだん使いの主力", "Claude Sonnet 4.6"),
    ("いちばん難しい作業", "Claude Opus 4.8"),
    ("コーディング", "GPT-5.3-Codex"),
]

ACCENT = RGBColor(0xD9, 0x73, 0x57)   # Claude系のオレンジ
DARK = RGBColor(0x22, 0x22, 0x22)
GRAY = RGBColor(0x66, 0x66, 0x66)


def build_pptx(path):
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(5.63)
    blank = prs.slide_layouts[6]

    # 1. 表紙
    s = prs.slides.add_slide(blank)
    tb = s.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(8.8), Inches(1.5)).text_frame
    tb.word_wrap = True
    tb.text = TITLE
    tb.paragraphs[0].font.size = Pt(36); tb.paragraphs[0].font.bold = True
    tb.paragraphs[0].font.color.rgb = DARK
    p = tb.add_paragraph(); p.text = SUBTITLE
    p.font.size = Pt(16); p.font.color.rgb = GRAY

    # 2. 比較表
    s = prs.slides.add_slide(blank)
    th = s.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6)).text_frame
    th.text = "料金と用途（安い順）"; th.paragraphs[0].font.size = Pt(22); th.paragraphs[0].font.bold = True
    rows, cols = len(ROWS) + 1, len(COLS)
    tbl = s.shapes.add_table(rows, cols, Inches(0.5), Inches(1.1), Inches(9), Inches(3.9)).table
    tbl.columns[0].width = Inches(3.0); tbl.columns[1].width = Inches(1.2)
    tbl.columns[2].width = Inches(1.2); tbl.columns[3].width = Inches(3.6)
    for c, name in enumerate(COLS):
        cell = tbl.cell(0, c); cell.text = name
        cell.text_frame.paragraphs[0].font.size = Pt(14); cell.text_frame.paragraphs[0].font.bold = True
        cell.fill.solid(); cell.fill.fore_color.rgb = ACCENT
        cell.text_frame.paragraphs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(ROWS, start=1):
        for c, val in enumerate(row):
            cell = tbl.cell(r, c); cell.text = val
            cell.text_frame.paragraphs[0].font.size = Pt(13)

    # 3. 結論
    s = prs.slides.add_slide(blank)
    th = s.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6)).text_frame
    th.text = "結論：用途別のおすすめ"; th.paragraphs[0].font.size = Pt(22); th.paragraphs[0].font.bold = True
    body = s.shapes.add_textbox(Inches(0.7), Inches(1.2), Inches(8.6), Inches(3.6)).text_frame
    body.word_wrap = True
    for i, (use, model) in enumerate(CONCLUSION):
        p = body.paragraphs[0] if i == 0 else body.add_paragraph()
        p.text = f"{use} → {model}"
        p.font.size = Pt(20); p.space_after = Pt(14)
        p.font.color.rgb = DARK
    prs.save(path)


def jp_font(size):
    for path in (r"C:\Windows\Fonts\meiryo.ttc", r"C:\Windows\Fonts\YuGothM.ttc",
                 r"C:\Windows\Fonts\YuGothR.ttc", r"C:\Windows\Fonts\msgothic.ttc"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render_preview(path):
    """3枚のスライドを縦に並べたプレビュー画像（本に載せる用）。"""
    W, H, GAP = 1280, 720, 36
    accent = (0xD9, 0x73, 0x57); dark = (0x22, 0x22, 0x22); gray = (0x88, 0x88, 0x88)
    line = (0xDD, 0xDD, 0xDD)
    slides = []

    def new_slide():
        img = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 16, H], fill=accent)  # 左の帯
        return img, d

    # 1. 表紙
    img, d = new_slide()
    d.text((80, 280), TITLE, font=jp_font(54), fill=dark)
    d.text((80, 370), SUBTITLE, font=jp_font(24), fill=gray)
    slides.append(img)

    # 2. 比較表
    img, d = new_slide()
    d.text((60, 40), "料金と用途（安い順）", font=jp_font(36), fill=dark)
    xs = [60, 470, 620, 780]; widths = [410, 150, 160, 440]
    top = 130; rowh = 78
    fh = jp_font(26); fhb = jp_font(26)
    d.rectangle([60, top, 60 + sum(widths), top + rowh], fill=accent)
    for x, name in zip(xs, COLS):
        d.text((x + 14, top + 22), name, font=fhb, fill="white")
    for r, row in enumerate(ROWS, start=1):
        y = top + rowh * r
        if r % 2 == 0:
            d.rectangle([60, y, 60 + sum(widths), y + rowh], fill=(0xF6, 0xF2, 0xEF))
        for x, val in zip(xs, row):
            d.text((x + 14, y + 22), val, font=fh, fill=dark)
    d.line([60, top, 60, top + rowh * (len(ROWS) + 1)], fill=line)
    slides.append(img)

    # 3. 結論
    img, d = new_slide()
    d.text((60, 40), "結論：用途別のおすすめ", font=jp_font(36), fill=dark)
    fy = jp_font(34)
    for i, (use, model) in enumerate(CONCLUSION):
        y = 170 + i * 110
        d.text((90, y), f"{use}", font=fy, fill=gray)
        d.text((90, y + 44), f"→ {model}", font=jp_font(38), fill=accent)
    slides.append(img)

    total = Image.new("RGB", (W, H * 3 + GAP * 2), "white")
    for i, s in enumerate(slides):
        total.paste(s, (0, i * (H + GAP)))
    total.save(path, quality=90)
    return total.size


if __name__ == "__main__":
    out_pptx = sys.argv[1] if len(sys.argv) > 1 else "ai_compare.pptx"
    out_png = sys.argv[2] if len(sys.argv) > 2 else "ai_slides.png"
    build_pptx(out_pptx)
    size = render_preview(out_png)
    print(f"pptx: {out_pptx}")
    print(f"png : {out_png}  {size}")
