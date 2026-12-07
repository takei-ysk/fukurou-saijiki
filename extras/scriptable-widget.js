// ふくろう歳時記 ウィジェット(Scriptable用)
// 1. App Storeで「Scriptable」(無料)を入れる  2. 右上の+で新しいスクリプトを作り、この内容を貼り付ける
// 3. 下の APP_URL を自分の公開URLに書き換える  4. ホーム画面にScriptableのウィジェット(小/中)を置き、長押し→編集→Scriptでこのスクリプトを選ぶ
const APP_URL = "https://<ユーザー名>.github.io/<リポジトリ名>/";
const LAT = 31.911, LON = 131.424; // 天気の場所(初期値:宮崎市)

const pad = n => String(n).padStart(2, "0");
const now = new Date();
const today = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
async function json(url) { const r = new Request(url); r.timeoutInterval = 15; return await r.loadJSON(); }

let kouName = "", yomi = "", flower = "", hk = "", moon = "", wx = "";
try {
  const cal = await json(APP_URL + "data/calendar.json");
  const kous = await json(APP_URL + "data/kou.json");
  let cur = null; for (const k of cal.kou) { if (k.date <= today) cur = k; else break; }
  const q = kous.find(x => x.no === cur.no);
  kouName = q.name; yomi = q.yomi; flower = q.flower.name; hk = q.flower.hanakotoba[0];
  let lm = null; for (const m of cal.lunarMonths) { if (m.start <= today) lm = m; else break; }
  const day = Math.round((new Date(today) - new Date(lm.start)) / 864e5) + 1;
  moon = `旧暦${lm.leap ? "閏" : ""}${lm.month}月${day}日`;
} catch (e) { kouName = "読み込めませんでした"; }
try {
  const w = await json(`https://api.open-meteo.com/v1/forecast?latitude=${LAT}&longitude=${LON}&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Asia%2FTokyo&forecast_days=2`);
  const d = w.daily;
  wx = `今日 ${Math.round(d.temperature_2m_max[0])}/${Math.round(d.temperature_2m_min[0])}℃ ・ 明日 降水${d.precipitation_probability_max[1]}%`;
} catch (e) { }

const wg = new ListWidget();
wg.backgroundColor = new Color("#fff6e8");
wg.url = APP_URL;
wg.setPadding(12, 14, 12, 14);
const t1 = wg.addText(`${now.getMonth() + 1}月${now.getDate()}日 ・ ${moon}`); t1.font = Font.mediumSystemFont(11); t1.textColor = new Color("#7a6a5c");
wg.addSpacer(4);
const t2 = wg.addText(kouName); t2.font = Font.boldSystemFont(20); t2.textColor = new Color("#3b3029"); t2.minimumScaleFactor = 0.6;
const t3 = wg.addText(yomi); t3.font = Font.systemFont(10); t3.textColor = new Color("#7a6a5c"); t3.minimumScaleFactor = 0.6;
wg.addSpacer(6);
const t4 = wg.addText(`花 ${flower}「${hk}」`); t4.font = Font.mediumSystemFont(12); t4.textColor = new Color("#b4533a"); t4.minimumScaleFactor = 0.7;
if (wx) { wg.addSpacer(4); const t5 = wg.addText(wx); t5.font = Font.systemFont(10); t5.textColor = new Color("#2e4a6b"); t5.minimumScaleFactor = 0.7; }
wg.refreshAfterDate = new Date(Date.now() + 3 * 3600e3);
Script.setWidget(wg);
if (!config.runsInWidget) await wg.presentMedium();
Script.complete();
