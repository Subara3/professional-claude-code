# 主要AIモデル 料金調査ログ（2026年6月）

Claudeに「主要AIモデルの料金を調べて」と頼んだ結果を、各社の公式ページで検証した記録。
AIの調べ物は「それっぽい一つの数字」を出しがちなので、必ず一次情報で裏を取る。

| モデル | 調査結果（入力/出力, USD/1Mトークン）| 公式で確認した値 | 判定 | 出典 |
|---|---|---|---|---|
| DeepSeek V4 Flash | $0.14 / $0.28 | $0.14 / $0.28（キャッシュミス時）| 一致 | https://api-docs.deepseek.com/quick_start/pricing |
| Claude Haiku 4.5 | $1 / $5 | $1 / $5 | 一致 | https://platform.claude.com/docs/en/about-claude/pricing |
| GPT-5.3-Codex | $1.75 / $14 | $1.75 / $14 | 一致 | https://developers.openai.com/api/docs/pricing |
| Gemini 3.1 Pro | $2 / $12 | ≤20万tok: $2/$12 ／ 20万超: $4/$18 | 要訂正（段階制）| https://ai.google.dev/gemini-api/docs/pricing |
| Claude Sonnet 4.6 | $3 / $15 | $3 / $15 | 一致 | https://platform.claude.com/docs/en/about-claude/pricing |
| Claude Opus 4.8 | $5 / $25 | $5 / $25 | 一致 | https://platform.claude.com/docs/en/about-claude/pricing |

## 見つかった訂正・補足
- **Gemini 3.1 Pro は段階制**。表の $2/$12 は20万トークン以下のときの料金で、20万トークンを超えると $4/$18 に上がる。正式名称は「Gemini 3.1 Pro Preview」。
- **DeepSeek V4 Flash の $0.14** はキャッシュミス時の入力料金。キャッシュヒット時は $0.0028 とぐっと安い。
- GPT・Claude各モデルは、入力/出力とも公式の数字と一致した。

## 教訓
最初に出てきた表は、ぱっと見きれいでも、段階制・キャッシュ料金・「Preview」表記といった条件を落としていることがある。
表をそのまま信じず、各モデル1行ずつ公式ページに当たって確認するのが安全。
