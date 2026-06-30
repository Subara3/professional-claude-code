# examples/05-discord-routine — 毎朝の日報をDiscordへ

claude.ai のルーチンが Markdown を git push し、GitHub Actions が Discord webhook に POST する流れ。
claude.ai のサンドボックスから直接 Discord は叩けない（egress allowlist 外）ので、間に GitHub Actions を一段挟む。

## やったこと

1. 空の private リポジトリを作る
   GitHub の Web UI で `<owner>/daily-brief` のような空 repo を作る。

2. claude.ai の GitHub App にそのリポジトリを追加する
   `github.com/settings/installations` → Claude → Repository access で、作った repo を選択。
   これを忘れると、ルーチン側からの clone が通らない。

3. Discord webhook を Actions Secret に登録する

   ```
   gh secret set DISCORD_WEBHOOK_URL \
     --repo <owner>/daily-brief \
     --body "https://discord.com/api/webhooks/..."
   ```

4. Workflow を commit する（このフォルダの `.github/workflows/post-to-discord.yml`）

   ポイント：
   - `paths: ['posts/**.md']` で `posts/` 配下の `.md` 変更だけをトリガにする
   - User-Agent ヘッダを必ずセットする（urllib のデフォルト UA は Cloudflare に bot 判定されて 403 になる）
   - Discord の2000字制限に引っかからないよう、段落境界で分割。チャンク間に 1.2 秒 sleep
   - `fetch-depth: 2` で直前 commit を確保し、diff で「今回追加された投稿」だけを送る

5. claude.ai のルーチンを作る
   - `cron_expression: "0 21 * * *"`（06:00 JST = 21:00 UTC）
   - `session_context.sources: [{git_repository: {url: "https://github.com/<owner>/daily-brief"}}]`
   - プロンプトは「harness が clone 済みの前提で、WebSearch → Markdown 生成 → `posts/$DATE.md` に write → git add/commit/push origin main」

6. 完成
   翌朝 06:00 JST に Discord に流れてくる。確かめたければ実行ボタンを押す。
