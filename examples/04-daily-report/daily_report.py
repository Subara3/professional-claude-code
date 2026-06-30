#!/usr/bin/env python3
"""業務日報のExcelを、毎回まったく同じ書式で作る。

日報の項目:
  - タイトル
  - 期間（自 YYYY-MM-DD 〜 至 YYYY-MM-DD）
  - 氏名
  - 作業明細（日付・案件/プロジェクト・作業内容・所要時間）を複数行
  - 所要時間の合計（自動計算）
  - 所感・成果 / 課題・申し送り

使い方:
    python daily_report.py

中身は空でも「枠」を毎回同じ形で出す。make_report() は第3段（対話版）・
第4段（GUI版）からも使い回す。
"""
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill

# 作業明細テーブルの列見出し
COLUMNS = ["日付", "案件・プロジェクト", "作業内容", "所要時間(h)"]
MIN_ROWS = 8  # 明細の最低行数（空でもこの数だけ枠を出す）

_thin = Side(style="thin", color="AAAAAA")
_BORDER = Border(left=_thin, right=_thin, top=_thin, bottom=_thin)
_TITLE_FILL = PatternFill("solid", fgColor="1F3A5F")
_HEAD_FILL = PatternFill("solid", fgColor="DCE6F1")
_LABEL_FILL = PatternFill("solid", fgColor="F2F2F2")
_CENTER = Alignment(horizontal="center", vertical="center")
_TOPLEFT = Alignment(horizontal="left", vertical="top", wrap_text=True)


def make_report(report=None):
    """業務日報Excelを作り、ファイル名を返す。

    report は次の形の辞書（省略した項目は空欄になる）:
        {
            "タイトル": "...",
            "氏名": "...",
            "開始日": "YYYY-MM-DD",
            "終了日": "YYYY-MM-DD",
            "作業": [{"日付":.., "案件":.., "作業内容":.., "所要時間":..}, ...],
            "所感": "...",
            "課題": "...",
        }
    """
    report = report or {}
    today = date.today().isoformat()
    wb = Workbook()
    ws = wb.active
    ws.title = "業務日報"

    # --- タイトル（A1:D1 を結合）---
    ws.merge_cells("A1:D1")
    c = ws["A1"]
    c.value = report.get("タイトル") or "業務日報"
    c.font = Font(bold=True, size=16, color="FFFFFF")
    c.alignment = _CENTER
    c.fill = _TITLE_FILL
    ws.row_dimensions[1].height = 30

    # --- 期間・氏名 ---
    def label_value(row, label, value):
        lc = ws.cell(row=row, column=1, value=label)
        lc.font = Font(bold=True)
        lc.fill = _LABEL_FILL
        lc.border = _BORDER
        lc.alignment = _CENTER
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=4)
        vc = ws.cell(row=row, column=2, value=value)
        vc.border = _BORDER
        vc.alignment = Alignment(horizontal="left", vertical="center")
        for col in (3, 4):
            ws.cell(row=row, column=col).border = _BORDER

    label_value(2, "期間", f"{report.get('開始日', today)} 〜 {report.get('終了日', today)}")
    label_value(3, "氏名", report.get("氏名", ""))

    # --- 作業明細テーブル ---
    head = 5
    for col, name in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=head, column=col, value=name)
        cell.font = Font(bold=True)
        cell.fill = _HEAD_FILL
        cell.alignment = _CENTER
        cell.border = _BORDER

    rows = report.get("作業", [])
    n = max(len(rows), MIN_ROWS)
    for i in range(n):
        r = head + 1 + i
        item = rows[i] if i < len(rows) else {}
        ws.cell(row=r, column=1, value=item.get("日付", "")).border = _BORDER
        ws.cell(row=r, column=2, value=item.get("案件", "")).border = _BORDER
        ws.cell(row=r, column=3, value=item.get("作業内容", "")).border = _BORDER
        h = ws.cell(row=r, column=4, value=item.get("所要時間", ""))
        h.border = _BORDER
        h.alignment = Alignment(horizontal="center")
    last = head + n

    # 合計行
    sum_label = ws.cell(row=last + 1, column=3, value="合計")
    sum_label.font = Font(bold=True)
    sum_label.alignment = Alignment(horizontal="right")
    total = ws.cell(row=last + 1, column=4, value=f"=SUM(D{head + 1}:D{last})")
    total.font = Font(bold=True)
    total.alignment = Alignment(horizontal="center")

    # --- 所感・課題（複数行ぶん結合）---
    def text_block(start_row, label, value):
        lc = ws.cell(row=start_row, column=1, value=label)
        lc.font = Font(bold=True)
        lc.fill = _LABEL_FILL
        lc.alignment = Alignment(horizontal="center", vertical="top")
        ws.merge_cells(start_row=start_row, start_column=1, end_row=start_row + 2, end_column=1)
        ws.merge_cells(start_row=start_row, start_column=2, end_row=start_row + 2, end_column=4)
        vc = ws.cell(row=start_row, column=2, value=value)
        vc.alignment = _TOPLEFT
        for r in range(start_row, start_row + 3):
            for col in range(1, 5):
                ws.cell(row=r, column=col).border = _BORDER

    text_block(last + 3, "所感・成果", report.get("所感", ""))
    text_block(last + 6, "課題・申し送り", report.get("課題", ""))

    for col, width in {"A": 14, "B": 22, "C": 44, "D": 12}.items():
        ws.column_dimensions[col].width = width

    filename = f"日報_{today}.xlsx"
    wb.save(filename)
    return filename


if __name__ == "__main__":
    print(f"作成しました: {make_report()}")
