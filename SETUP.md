# ふくろう歳時記 セットアップの手引き

PCで1〜4、iPhoneで5〜8を行います。所要時間は全部で40分ほどです。
例として、リポジトリ名を `fukurou-saijiki`、公開URLを `https://takei-ysk.github.io/fukurou-saijiki/` とします。

## 1. GitHubで公開する(PC・10分)
1. github.com/new で Repository name に `fukurou-saijiki`、**Public** を選び、「Add a README file」にチェックして Create repository。
   - Public なので季節の記事データは誰でも見られます(個人の記録や誕生日はiPhoneの中だけにあり、公開されません)。
2. ZIPを展開し、リポジトリの「Add file → Upload files」に **フォルダの中身** をドラッグ → Commit changes。
   - 一番上に `index.html` が並んでいればOKです。
3. Settings → Pages → Source:Deploy from a branch、Branch:`main` / `(root)` → Save。1〜2分で公開URLが表示されます。

## 2. Claudeがリポジトリをさわれるようにする(PC・3分)
- GitHub 右上のアイコン → Settings → Applications → Claude → Configure → Repository access に `fukurou-saijiki` を追加 → Save。

## 3. クラウド環境を作る(PC・5分)
- claude.ai/code の環境設定で新しい環境を作ります(名前:ふくろう歳時記)。
- Network は **Limited** にして、Allowed domains に次を1行ずつ入れます。
  ```
  www.nao.ac.jp
  eco.mtk.nao.ac.jp
  www.nippon.com
  www.data.jma.go.jp
  pypi.org
  files.pythonhosted.org
  ```
  - 調べものはWeb検索を中心に行います。タスクの報告に「読めなかった情報源」が出たら、そのドメインを足してください。

## 4. 毎週の更新タスクを作る(PC・5分)
- claude.ai/code/routines → New task →(選択が出たら)Set up manually
- 名前:ふくろう歳時記の更新 / Trigger:Schedule で **毎週日曜 6:00** / Repository:fukurou-saijiki / Cloud environment:3で作った環境
- 指示文:
  ```
  このリポジトリの CLAUDE.md の手順に従って、これから3週間ぶんの七十二候の中身、日ごとの歴史と行事、星、旅の場所を追加し、scripts/validate.py で確認してから main ブランチに直接 push してください。
  ```
- Create → **Run now**(初回は15〜30分)。終わったら、実行画面の最後の報告を見て、件数と読めなかった情報源を確認します。

## 5. iPhoneのホーム画面に置く(1分)
- Safariで公開URLを開く → 共有ボタン → 「ホーム画面に追加」(「Webアプリとして開く」はオンのまま)。
- 初めて開くと、地元は宮崎県になっています。ずかんタブ右上の歯車(または、ホーム上部の「宮崎 ▾」)から変えられます。

## 6. 前の晩に天気で通知する(ショートカット・10分)
アプリの「設定 → 天気で知らせる条件 → 前日の夜に通知する」にある **URLをコピー** しておきます。
1. 「ショートカット」アプリ → 下の「オートメーション」→ 右上の + →「時刻」→ 時刻 **20:00**、繰り返し **毎日**、**「すぐに実行」** を選んで「次へ」。
2. 「新規の空のオートメーション」を選び、次のアクションを順に追加します。
   1. **URLの内容を取得**:コピーしたURLを貼る
   2. **辞書の値を取得**:キー `daily`(入力は「URLの内容」)
   3. **辞書の値を取得**:キー `precipitation_probability_max`(入力は前の「辞書の値」)
   4. **リストから項目を取得**:「インデックスの項目」、インデックス **2**(2番目=明日)
   5. **if**:「入力」が「次より大きいか等しい」**50** → その中に **通知を表示**「あしたは雨の予報(降水確率○%)。傘を忘れずに」(「○」には「リストの項目」を差し込む)
3. 暑さ・寒さも知らせたい場合は、2〜5をもう一組ずつ足します(手順2の「辞書の値」をそのまま使えます)。
   - 暑さ:キー `temperature_2m_max`、インデックス2、「次より大きいか等しい」**33**、通知「あしたは○℃まで上がります」
   - 寒さ:キー `temperature_2m_min`、インデックス2、「次より小さいか等しい」**0**、通知「あしたの朝は○℃まで冷え込みます」
4. 完了。試すときはオートメーションを開いて ▶ で実行します。
- 条件の数字はアプリの設定と合わせておくと、ホームの一言と通知がそろいます。Apple Watchにも届きます。
- 天気のデータ:Open-Meteo.com(個人の非商用利用は無料、出典表示が条件)。気象警報は含まないので、警報はiPhoneの緊急速報に任せます。

## 7. iPhoneのカレンダーに季節の予定を入れる(2分)
- 設定 → カレンダー → アカウント → アカウントを追加 → その他 → **照会するカレンダーを追加**
- サーバに `https://takei-ysk.github.io/fukurou-saijiki/data/koyomi.ics` を入れて次へ → 保存。
- 二十四節気・七十二候・雑節・行事・星の予定が入り、毎週の更新タスクで1年先まで自動で延びます。
- 大切な人の誕生日と旅の予定は、アプリの「設定 → カレンダー用ファイルを作る」から取り込みます(1週間前に通知が付きます)。

## 8. ホーム画面のウィジェット(Scriptable・5分・お好みで)
1. App Storeで「Scriptable」(無料)を入れる。
2. ZIPの `extras/scriptable-widget.js` の中身をコピーし、Scriptableで新しいスクリプトに貼り付ける。
3. 先頭の `APP_URL` を自分の公開URLに書き換える(天気の場所を変えたいときは `LAT`・`LON` も)。
4. ホーム画面を長押し → + → Scriptable のウィジェット(小か中)を置く → ウィジェットを長押し → 編集 → Script で選ぶ。
- 今日の候・花と花言葉・旧暦・天気が、アプリを開かずに見られます。

## つまずいたとき
- **新しい中身が増えない**:タスクの報告を見る。「読めなかった情報源」があれば、3の Allowed domains に足す。
- **写真が出ない**:Wikimedia Commonsで見つからない項目は、イラストのまま表示します。タスクが写真検索語を直していきます。
- **記録が消えるのが心配**:設定 → 記録のバックアップ → ファイルに保存。機種変更のときは「ファイルから戻す」。
