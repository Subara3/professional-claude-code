#!/usr/bin/env python3
"""ファイル名をClaudeに渡して「行き先フォルダ」と「重要度」を判断させ、振り分ける。

拡張子だけでは決められない曖昧な仕分け（重要度など）を、APIでClaudeに判断させる例。
ルールベースの sort_files.ps1 と違い、ファイル名の意味を読んで振り分ける。

使い方:
    set ANTHROPIC_API_KEY=sk-ant-...      （PowerShellなら $env:ANTHROPIC_API_KEY="..."）
    pip install anthropic
    python sort_files_ai.py <フォルダ> [--yes]

各ファイルを <フォルダ>/<重要度>/<行き先>/ へ動かし、記録を move_log.txt に残す。
"""
import sys
from pathlib import Path
from typing import Literal

import anthropic
from pydantic import BaseModel, Field

MODEL = "claude-haiku-4-5"  # 分類のような単純作業向きの、安くて速いモデル

SYSTEM = (
    "あなたはファイル整理のアシスタントです。"
    "ファイル名だけを手がかりに、適切な行き先フォルダ名と重要度を判断します。"
)


class Decision(BaseModel):
    """Claudeに返させる構造化出力（JSONスキーマとして渡される）。"""
    folder: str = Field(description="行き先サブフォルダ名（例: 請求書, 写真, 仕事, その他）")
    importance: Literal["高", "中", "低"] = Field(description="重要度")
    reason: str = Field(description="そう判断した理由を一文で")


def classify(client: anthropic.Anthropic, filename: str) -> Decision:
    """ファイル名をClaudeに渡し、行き先と重要度を構造化出力で受け取る。"""
    response = client.messages.parse(
        model=MODEL,
        max_tokens=300,
        system=SYSTEM,
        messages=[{"role": "user", "content": f"このファイルを分類して: {filename}"}],
        output_format=Decision,  # スキーマに沿ったJSONを保証する
    )
    return response.parsed_output


def main() -> None:
    paths = [a for a in sys.argv[1:] if not a.startswith("-")]
    auto_yes = "--yes" in sys.argv
    if not paths:
        print("使い方: python sort_files_ai.py <フォルダ> [--yes]")
        return

    folder = Path(paths[0])
    client = anthropic.Anthropic()  # ANTHROPIC_API_KEY を環境変数から読む

    # まず全ファイルをClaudeに判断させ、計画を立てる
    plan = []
    for f in sorted(folder.iterdir()):
        if f.is_dir() or f.name == "move_log.txt":
            continue
        d = classify(client, f.name)
        plan.append((f, d))
        print(f"  {f.name}  ->  {d.importance}/{d.folder}/   （{d.reason}）")

    if not plan:
        print("対象ファイルがありません。")
        return
    if not auto_yes and input("実行しますか？ (y/N): ").strip() != "y":
        print("中止しました。")
        return

    # 判断に従って振り分け、move_log.txt に記録する
    log = []
    for f, d in plan:
        dest = folder / d.importance / d.folder
        dest.mkdir(parents=True, exist_ok=True)
        to = dest / f.name
        f.rename(to)
        log.append(f"{f}\t{to}")
    (folder / "move_log.txt").write_text("\n".join(log), encoding="utf-8")
    print(f"完了しました。{len(plan)} 件を振り分けました。")


if __name__ == "__main__":
    main()
