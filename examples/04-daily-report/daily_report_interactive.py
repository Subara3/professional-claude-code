#!/usr/bin/env python3
"""第3段：実行すると項目を順に聞いてきて、答えを業務日報Excelに書き込む。

daily_report.py（第2段）の make_report() を使い回す。
タイトル・期間・氏名を聞いたあと、作業を1件ずつ（日付・案件・作業内容・所要時間）
くり返し聞き、作業内容を空Enterすると締めて、最後に所感・課題を聞く。
"""
from datetime import date
from daily_report import make_report


def ask(prompt, default=""):
    s = input(f"{prompt} > ").strip()
    return s or default


def main():
    today = date.today().isoformat()
    print("=== 業務日報をつくります（作業内容を空欄でEnterすると締めます）===")

    report = {
        "タイトル": ask("タイトル", "業務日報"),
        "氏名": ask("氏名"),
        "開始日": ask("開始日 (YYYY-MM-DD)", today),
        "終了日": ask("終了日 (YYYY-MM-DD)", today),
        "作業": [],
    }

    n = 1
    while True:
        print(f"--- 作業 {n} 件目 ---")
        naiyou = ask("作業内容")
        if not naiyou:
            break
        report["作業"].append({
            "日付": ask("  日付", today),
            "案件": ask("  案件・プロジェクト"),
            "作業内容": naiyou,
            "所要時間": ask("  所要時間(h)"),
        })
        n += 1

    report["所感"] = ask("所感・成果")
    report["課題"] = ask("課題・申し送り")

    print(f"作成しました: {make_report(report)}（作業 {len(report['作業'])} 件）")


if __name__ == "__main__":
    main()
