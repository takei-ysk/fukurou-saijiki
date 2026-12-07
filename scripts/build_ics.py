"""カレンダー購読用の data/koyomi.ics を作る(今日から1年分の二十四節気・七十二候・雑節・行事・星)。
iPhoneの「設定 → カレンダー → アカウント → アカウントを追加 → その他 → 照会するカレンダーを追加」で
https://<ユーザー名>.github.io/<リポジトリ名>/data/koyomi.ics を登録すると、自動で更新される。
使い方: python3 scripts/build_ics.py
"""
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "data"
JST = timezone(timedelta(hours=9))


def esc(s):
    return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def main():
    cal = json.loads((D / "calendar.json").read_text(encoding="utf-8"))
    kou = {k["no"]: k for k in json.loads((D / "kou.json").read_text(encoding="utf-8"))}
    days = json.loads((D / "days.json").read_text(encoding="utf-8"))
    sky = json.loads((D / "sky.json").read_text(encoding="utf-8"))
    today = datetime.now(JST).date()
    end = today + timedelta(days=366)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//fukurou-saijiki//JP", "CALSCALE:GREGORIAN",
         "X-WR-CALNAME:ふくろう歳時記", "X-WR-TIMEZONE:Asia/Tokyo", "REFRESH-INTERVAL;VALUE=DURATION:P1D"]

    def ev(d, uid, summary, desc=""):
        L.extend(["BEGIN:VEVENT", f"UID:{uid}@fukurou-saijiki", f"DTSTAMP:{stamp}",
                  f"DTSTART;VALUE=DATE:{d:%Y%m%d}", f"DTEND;VALUE=DATE:{d + timedelta(days=1):%Y%m%d}",
                  f"SUMMARY:{esc(summary)}"] + ([f"DESCRIPTION:{esc(desc)}"] if desc else []) + ["TRANSP:TRANSPARENT", "END:VEVENT"])

    for k in cal["kou"]:
        d = date.fromisoformat(k["date"])
        if today <= d <= end:
            q = kou[k["no"]]
            ev(d, f"kou-{k['date']}", (f"【{k['sekki']}】" if k.get("sekki") else "") + q["name"],
               f"{q['yomi']}。{q['meaning']}頃。花:{q['flower']['name']}(花言葉:{'・'.join(q['flower']['hanakotoba'])})")
    for z in cal["zassetsu"]:
        d = date.fromisoformat(z["date"])
        if today <= d <= end:
            ev(d, f"z-{z['date']}-{z['name']}", z["name"], "雑節")
    d = today
    while d <= end:
        for i, e in enumerate(days["events"].get(d.strftime("%m-%d"), [])):
            ev(d, f"e-{d}-{i}", e["name"], e["one"])
        d += timedelta(days=1)
    for s in sky["events"]:
        d = date.fromisoformat(s["date"])
        if today <= d <= end:
            ev(d, f"s-{s['date']}-{s['name']}", "★" + s["name"], s["one"])
    L.append("END:VCALENDAR")
    (D / "koyomi.ics").write_text("\r\n".join(L) + "\r\n", encoding="utf-8")
    print("OK: data/koyomi.ics", sum(1 for x in L if x == "BEGIN:VEVENT"), "件")


if __name__ == "__main__":
    main()
