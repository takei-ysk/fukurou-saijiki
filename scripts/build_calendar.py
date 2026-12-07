"""暦データ(二十四節気・七十二候・雑節・旧暦の月・月の満ち欠け)を計算して data/calendar.json に書く。

使い方: pip install ephem  →  python3 scripts/build_calendar.py 2025 2032
太陽黄経・月の位相は ephem(天文計算ライブラリ)で求め、日本時間(JST)の日付にする。
年を延ばすときだけ実行すればよい(タスクの毎回の更新では不要)。
"""
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import ephem

JST = timezone(timedelta(hours=9))
OUT = Path(__file__).resolve().parent.parent / "data" / "calendar.json"
SEKKI = ["春分", "清明", "穀雨", "立夏", "小満", "芒種", "夏至", "小暑", "大暑", "立秋", "処暑", "白露",
         "秋分", "寒露", "霜降", "立冬", "小雪", "大雪", "冬至", "小寒", "大寒", "立春", "雨水", "啓蟄"]  # 黄経0°から15°ごと
# ephemの結果は国立天文台の発表より4〜5分早いので補正する(2026・2027年の暦要項と照合)
FIX = timedelta(minutes=5)
CHUKI = {330: 1, 0: 2, 30: 3, 60: 4, 90: 5, 120: 6, 150: 7, 180: 8, 210: 9, 240: 10, 270: 11, 300: 12}


def sun_lon(d):
    s = ephem.Sun(d)
    return math.degrees(ephem.Ecliptic(s, epoch=d).lon) % 360


def crossing(target, start, end):
    """start〜end の間で太陽黄経が target 度になる時刻(ephem.Date)"""
    def f(d):
        x = (sun_lon(d) - target + 540) % 360 - 180
        return x
    a, b = ephem.Date(start), ephem.Date(end)
    fa = f(a)
    for _ in range(60):
        m = ephem.Date((a + b) / 2)
        fm = f(m)
        if (fa < 0) == (fm < 0):
            a, fa = m, fm
        else:
            b = m
    return ephem.Date((a + b) / 2)


def jst(d):
    return ephem.Date(d).datetime().replace(tzinfo=timezone.utc).astimezone(JST)


def ymd(dt):
    return dt.strftime("%Y-%m-%d")


def main():
    y0, y1 = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (2025, 2032)
    # 5度ごとの通過時刻(前年冬〜翌年春まで少し広めに)
    terms = []
    d = ephem.Date(f"{y0 - 1}/11/01")
    stop = ephem.Date(f"{y1 + 1}/03/01")
    while d < stop:
        lon = sun_lon(d)
        nxt = (math.floor(lon / 5) + 1) * 5 % 360
        t = crossing(nxt, d, ephem.Date(d + 6.5))
        terms.append((nxt, jst(t) + FIX))
        d = ephem.Date(t + 1)
    kou = []
    for lon, t in terms:
        no = int(((lon - 315) % 360) / 5) + 1  # 立春初候 = 1
        e = {"no": no, "lon": lon, "date": ymd(t), "time": t.strftime("%H:%M")}
        if lon % 15 == 0:
            e["sekki"] = SEKKI[lon // 15]
        kou.append(e)
    # 新月・満月など
    phases = []
    d = ephem.Date(f"{y0 - 1}/11/01")
    while d < stop:
        nm = ephem.next_new_moon(d)
        phases.append({"type": "new", "date": ymd(jst(nm)), "time": jst(nm).strftime("%H:%M")})
        for name, fn in (("first", ephem.next_first_quarter_moon), ("full", ephem.next_full_moon), ("last", ephem.next_last_quarter_moon)):
            p = fn(nm)
            phases.append({"type": name, "date": ymd(jst(p)), "time": jst(p).strftime("%H:%M")})
        d = ephem.Date(nm + 1)
    phases.sort(key=lambda x: x["date"] + x["time"])
    # 旧暦の月(朔日を含む日を1日とする。中気を含む月に番号、含まなければ閏月)
    news = [p for p in phases if p["type"] == "new"]
    chuki = [(CHUKI[lon], t.date()) for lon, t in terms if lon in CHUKI]
    months = []
    for a, b in zip(news, news[1:]):
        s = datetime.strptime(a["date"], "%Y-%m-%d").date()
        e = datetime.strptime(b["date"], "%Y-%m-%d").date()
        inside = [m for m, cd in chuki if s <= cd < e]
        months.append({"start": a["date"], "month": inside[0] if inside else None})
    for i, m in enumerate(months):
        if m["month"] is None:
            m["month"] = months[i - 1]["month"]
            m["leap"] = True
    # 雑節
    def kdate(lon, year):
        for l, t in terms:
            if l == lon and t.year == year:
                return t.date()
        base = lon - lon % 5
        for l, t in terms:
            if l == base and t.year == year:
                u = t.astimezone(timezone.utc)
                c = crossing(lon, ephem.Date(u.strftime("%Y/%m/%d %H:%M")), ephem.Date(u.strftime("%Y/%m/%d %H:%M")) + 6)
                return (jst(c) + FIX).date()
    zassetsu = []
    for y in range(y0, y1 + 1):
        rs = kdate(315, y)
        sb, ab = kdate(0, y), kdate(180, y)
        add = lambda n, dt: zassetsu.append({"name": n, "date": dt.isoformat()})
        add("節分", rs - timedelta(days=1))
        add("春の彼岸入り", sb - timedelta(days=3)); add("春の彼岸明け", sb + timedelta(days=3))
        add("八十八夜", rs + timedelta(days=87))
        add("入梅", kdate(80, y)); add("半夏生", kdate(100, y))
        add("二百十日", rs + timedelta(days=209)); add("二百二十日", rs + timedelta(days=219))
        add("秋の彼岸入り", ab - timedelta(days=3)); add("秋の彼岸明け", ab + timedelta(days=3))
        for lon, n in ((297, "冬の土用入り"), (27, "春の土用入り"), (117, "夏の土用入り"), (207, "秋の土用入り")):
            add(n, kdate(lon, y))
    zassetsu.sort(key=lambda x: x["date"])
    out = {"range": [y0, y1], "note": "日付は日本時間。ephemで計算(国立天文台の暦要項と照合済みの年あり)",
           "kou": [k for k in kou if y0 - 1 <= int(k["date"][:4]) <= y1 + 1],
           "zassetsu": zassetsu, "moon": phases, "lunarMonths": months}
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("OK", OUT, len(out["kou"]), "kou", len(months), "months")


if __name__ == "__main__":
    main()
