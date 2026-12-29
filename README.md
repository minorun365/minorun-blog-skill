# minorun-blog-skill

技術ブログを書くときの構成・文章・図の型をまとめたスキルです。Claude Code や Codex など、スキルに対応した AI エージェントで使えます。Qiita を中心に、Zenn や note、会社のブログにも使えます。

AI にブログを書かせると、太字の箇条書きや決め台詞が並び、情報を詰め込んだだけの記事になることが多いです。作者の [@minorun365](https://x.com/minorun365) が自分の記事を書きながらエージェントに何度も出してきた指示を、規則と検査スクリプトにまとめました。

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/minorun365/minorun-blog-skill/main/examples/preview-sp.png">
  <img src="examples/preview.png" alt="AIに任せた下書きと、このスキルで書いた見本の比較">
</picture>

## ファイル構成

| 場所 | 内容 |
|---|---|
| `skills/minorun-blog/SKILL.md` | 依頼から公開までの進め方、冒頭・段落・強調・リンクの作法、書いたあとの検査 |
| `references/story.md` | 書く前の筋書き、話の流れの11項目、記事の種類ごとの骨格 |
| `references/voice.md` | タイトルの型、語り口、説明の技法 |
| `references/ai-smell.md` | AI が書いた文に見える語・文・見出し・構成と、その直し方 |
| `references/figures.md` | 図を置くかどうかの判断、情報量、配色、余白の検査 |
| `references/qiita.md` | Qiita の記法とリンクカード、スマホでの行数の基準 |
| `scripts/` | 記事と図を測る検査スクリプト |
| `examples/` | 見本の記事と図。`broken` は検査が反応するかを確認するための、わざと崩した記事 |

見本は、作者が公園の池でヘラブナを釣った記録から書いた記事の一部です。場所と日付は伏せています。

## インストール

使っている AI エージェントに、この URL を渡して頼みます。

> https://github.com/minorun365/minorun-blog-skill のスキルを入れて

自分で入れるときは、次のコマンドを実行します。Node.js 22.20 以降が必要です。

```bash
npx skills add minorun365/minorun-blog-skill -g
```

入れ終わったら新しいセッションを始め、「先週試した新機能を Qiita の記事にまとめて」のように頼めば使えます。新しいバージョンが出たときは「minorun-blog-skill を最新にして」と頼むか、同じコマンドをもう一度実行すると更新できます。`references/voice.md` を書き換えているときは、更新の前に控えておいてください。

### インストールを頼まれた AI エージェントへ

1. 書き換えた `references/voice.md` があれば、先に別の場所へ控える。入れ直すと最初の内容に戻るため、入れたあとに書き戻す
2. `npx -y skills add minorun365/minorun-blog-skill -g -y` を実行する。最新にするよう頼まれたときも同じ。Node.js が無いか古くて実行できないときは、リポジトリを `git clone` し、`skills/minorun-blog` を自分のスキルのフォルダへコピーする。Claude Code は `~/.claude/skills/`、Codex や Gemini CLI は `~/.agents/skills/` に入れる
3. Python 3 が入っているか確認する。記事の検査4本は Python 3 だけで動く
4. 図も描く場合は、Node.js と Google Chrome があるか確認し、`npm i -g puppeteer-core` を入れる。図の検査と撮影は `NODE_PATH="$(npm root -g)"` を付けて実行する
5. 結果は、コマンドを見せずに、何が使えるようになったかと頼み方の例を平易な言葉で伝える
6. 以前のバージョンで使っていた `~/.claude/skill-repos/minorun-blog-skill` があれば、不要になったことをユーザーに伝え、了承を得てから消す

ブログを書くたびに読み込ませたいときは、プロジェクトの `AGENTS.md`（Claude Code は `CLAUDE.md`）に「ブログは minorun-blog スキルを読んでから書く」と1行足す。ユーザーの設定ファイルを書き換える操作が権限の都合で止められたら、回避せず、足す内容を示して本人に足してもらう。

## 検査スクリプト

記事を書き換えるたびに、スキルのフォルダで次の4本を実行します。普段は AI エージェントが実行します。

```bash
python3 scripts/check-phrases.py article.md   # AI が書いた文に出やすい語と形
python3 scripts/check-density.py article.md   # 段落・文・節の量（多すぎと少なすぎ）
python3 scripts/check-commas.py article.md    # 読点の打ちすぎと詰まり
python3 scripts/check-story.py article.md     # 筋の崩れ（警告だけ）
```

図は HTML で組み、余白と隙間を測ってから画像に撮ります。

```bash
export NODE_PATH="$(npm root -g)"
node scripts/check-figure-boxes.cjs figures.html    # 箱の中の文字と縁の余白
node scripts/check-figure-gaps.cjs figures.html     # 文字と、矢印や線の隙間
node scripts/check-figure-text.cjs figures.html     # スマホで縮んだときの文字の大きさ
node scripts/shot-figures.cjs figures.html img      # 図を1つずつ PNG に撮る
```

段落の長さは、スマホで1行25字の画面を基準にしています。媒体に合わせて `--line` オプションで変更できます。

## 文体のカスタマイズ

`references/voice.md` は作者個人の語り口です。自分の記事に使うときは、手で書いた記事を10本ほどエージェントに読ませて、このファイルを自分の文体に書き換えてもらってください。手順はファイルの最後にあります。構成・AI が書いた文の直し方・図・検査は、そのまま使えます。

## 参考文献

- [『AIが書く文章の読みにくさ 書き手なき時代の文章論』](https://techbookfest.org/product/inB6XNVwTuHRm3Mf6J0fgi)（晴 著、晴月文庫、技術書典21、2026年）

  `references/ai-smell.md` の項目をまとめるときに参考にした本です。AI が書いた文章のどこが読みにくいのかを、例文を1つずつ見ながら考えていきます。AI と一緒に文章を書く人におすすめです。[BOOTH](https://haru-44.booth.pm/items/9191242) でも買えます。

## License

Apache License 2.0. Copyright 2026 Minoru Onda
