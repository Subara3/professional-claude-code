#!/usr/bin/env python3
"""第4段：入力欄とボタンのある小さな画面で業務日報を作る。

Tkinter は Python に最初から付いている画面づくりの仕組み。
daily_report.py（第2段）の make_report() を使い回す。
タイトル・期間・氏名のヘッダーと、作業明細（日付・案件・作業内容・所要時間）の
入力行、所感・課題のメモ欄を持つ。
"""
import tkinter as tk
from tkinter import messagebox
from datetime import date
from daily_report import make_report

WORK_ROWS = 6  # 作業明細の入力行数


def main():
    today = date.today().isoformat()
    root = tk.Tk()
    root.title("業務日報")

    # --- ヘッダー（タイトル・期間・氏名）---
    head = tk.Frame(root)
    head.grid(row=0, column=0, sticky="w", padx=10, pady=(10, 4))
    header = {}
    for i, (key, label, default) in enumerate([
        ("タイトル", "タイトル", "業務日報"),
        ("氏名", "氏名", ""),
        ("開始日", "開始日", today),
        ("終了日", "終了日", today),
    ]):
        tk.Label(head, text=label).grid(row=i, column=0, sticky="e", padx=4, pady=2)
        e = tk.Entry(head, width=32)
        e.insert(0, default)
        e.grid(row=i, column=1, sticky="w", padx=4, pady=2)
        header[key] = e

    # --- 作業明細テーブル ---
    table = tk.LabelFrame(root, text="作業明細")
    table.grid(row=1, column=0, padx=10, pady=6, sticky="we")
    cols = [("日付", 12), ("案件・プロジェクト", 18), ("作業内容", 34), ("所要時間(h)", 8)]
    for c, (name, w) in enumerate(cols):
        tk.Label(table, text=name).grid(row=0, column=c, padx=3, pady=2)
    rows = []
    for r in range(1, WORK_ROWS + 1):
        cells = []
        for c, (_, w) in enumerate(cols):
            e = tk.Entry(table, width=w)
            if c == 0:
                e.insert(0, today)
            e.grid(row=r, column=c, padx=3, pady=1)
            cells.append(e)
        rows.append(cells)

    # --- 所感・課題 ---
    notes = tk.Frame(root)
    notes.grid(row=2, column=0, padx=10, pady=4, sticky="we")
    tk.Label(notes, text="所感・成果").grid(row=0, column=0, sticky="ne", padx=4)
    soukan = tk.Text(notes, width=50, height=3)
    soukan.grid(row=0, column=1, padx=4, pady=2)
    tk.Label(notes, text="課題・申し送り").grid(row=1, column=0, sticky="ne", padx=4)
    kadai = tk.Text(notes, width=50, height=3)
    kadai.grid(row=1, column=1, padx=4, pady=2)

    def save():
        works = []
        for cells in rows:
            naiyou = cells[2].get().strip()
            if not naiyou:
                continue  # 作業内容が空の行はスキップ
            works.append({
                "日付": cells[0].get().strip(),
                "案件": cells[1].get().strip(),
                "作業内容": naiyou,
                "所要時間": cells[3].get().strip(),
            })
        report = {
            "タイトル": header["タイトル"].get().strip() or "業務日報",
            "氏名": header["氏名"].get().strip(),
            "開始日": header["開始日"].get().strip() or today,
            "終了日": header["終了日"].get().strip() or today,
            "作業": works,
            "所感": soukan.get("1.0", "end").strip(),
            "課題": kadai.get("1.0", "end").strip(),
        }
        filename = make_report(report)
        messagebox.showinfo("保存しました", f"作成しました:\n{filename}\n作業 {len(works)} 件")

    tk.Button(root, text="保存", width=12, command=save).grid(
        row=3, column=0, sticky="e", padx=10, pady=(4, 12)
    )

    root.mainloop()


if __name__ == "__main__":
    main()
