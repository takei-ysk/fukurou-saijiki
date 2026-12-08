"""data/ の中身がアプリの読める形になっているかを確かめる。問題があれば終了コード1。
使い方: python3 scripts/validate.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "data"
errors = []
err = errors.append


def load(name):
    try:
        return json.loads((ROOT / name).read_text(encoding="utf-8"))
    except Exception as e:
        err(f"{name}: JSONとして読めません ({e})")
        return None


cal = load("calendar.json") or {}
for k in ("kou", "moon", "lunarMonths", "zassetsu"):
    if not cal.get(k):
        err(f"calendar.json: {k} がありません")

kou = load("kou.json") or []
if len(kou) != 72:
    err(f"kou.json: 72件必要です(今 {len(kou)} 件)")
for i, k in enumerate(kou):
    if k.get("no") != i + 1:
        err(f"kou.json[{i}]: no が順番になっていません")
    for f in ("sekki", "phase", "name", "yomi", "meaning", "flower"):
        if not k.get(f):
            err(f"kou.json 第{i+1}候: {f} がありません")
    fl = k.get("flower") or {}
    for f in ("name", "yomi", "hanakotoba", "one", "q"):
        if not fl.get(f):
            err(f"kou.json 第{i+1}候 flower: {f} がありません")
    if not isinstance(fl.get("hanakotoba"), list):
        err(f"kou.json 第{i+1}候: hanakotoba は配列")
    for cat in ("food", "drink"):
        x = k.get(cat)
        if x is None:
            continue
        for f in ("name", "one"):
            if not x.get(f):
                err(f"kou.json 第{i+1}候 {cat}: {f} がありません")
        if not isinstance(x.get("one"), list) or not 1 <= len(x.get("one", [])) <= 4:
            err(f"kou.json 第{i+1}候 {cat}: one は1〜4個の配列")
        for part in ("more", "deep"):
            for pair in x.get(part, []):
                if not (isinstance(pair, list) and len(pair) == 2):
                    err(f"kou.json 第{i+1}候 {cat}.{part}: [見出し, 本文] の形にしてください")
    if "drink" in k and k["drink"].get("type") not in ("焼酎", "ウイスキー", "日本酒", "ワイン", "ビール", "その他"):
        err(f"kou.json 第{i+1}候 drink.type が不正")
    for cat in ("word", "creature"):
        if cat in k and not (k[cat].get("name") and k[cat].get("one")):
            err(f"kou.json 第{i+1}候 {cat}: name と one が必要")

days = load("days.json") or {}
MD = re.compile(r"\d{2}-\d{2}$")
for part in ("events", "history"):
    for key, arr in (days.get(part) or {}).items():
        if not MD.match(key):
            err(f"days.json {part}: キー {key} は MM-DD")
        for e in arr:
            if not e.get("name") or not e.get("one"):
                err(f"days.json {part} {key}: name と one が必要")
            if part == "history" and not isinstance(e.get("year"), int):
                err(f"days.json history {key}: year は整数")
            if part == "history" and not isinstance(e.get("places", []), list):
                err(f"days.json history {key}: places は配列")

sky = load("sky.json") or {}
for s in sky.get("events", []):
    if not re.match(r"\d{4}-\d{2}-\d{2}$", s.get("date", "")) or not s.get("name"):
        err(f"sky.json: date(YYYY-MM-DD) と name が必要 {s}")
if len(sky.get("month", {})) != 12:
    err("sky.json: month は1〜12月の12件")

prefs = {p["name"] for p in (load("prefs.json") or [])}
if len(prefs) != 47:
    err("prefs.json: 47都道府県が必要")
ids = set()
for p in load("places.json") or []:
    if p.get("id") in ids:
        err(f"places.json: id が重複 {p.get('id')}")
    ids.add(p.get("id"))
    if p.get("pref") not in prefs:
        err(f"places.json {p.get('id')}: pref が都道府県名ではありません")
    if not p.get("months") or not all(1 <= m <= 12 for m in p["months"]):
        err(f"places.json {p.get('id')}: months は1〜12")
for d in load("drinks.json") or []:
    if d.get("type") not in ("焼酎", "ウイスキー", "日本酒", "ワイン", "ビール", "その他") or not d.get("months"):
        err(f"drinks.json {d.get('name')}: type か months が不正")
if len(load("months.json") or []) != 12:
    err("months.json: 12か月分が必要")
sea = load("seasonal.json") or []
sids = set()
for x in sea:
    if x.get("id") in sids:
        err(f"seasonal.json: id が重複 {x.get('id')}")
    sids.add(x.get("id"))
    if x.get("cat") not in ("flower", "tree", "veg", "fish", "fruit"):
        err(f"seasonal.json {x.get('id')}: cat は flower/tree/veg/fish/fruit")
    for f in ("name", "yomi", "one", "q"):
        if not x.get(f):
            err(f"seasonal.json {x.get('id')}: {f} がありません")
    if not x.get("months") or not all(1 <= m <= 12 for m in x["months"]):
        err(f"seasonal.json {x.get('id')}: months は1〜12")
    if x.get("cat") == "flower" and not x.get("hanakotoba"):
        err(f"seasonal.json {x.get('id')}: 花には hanakotoba が必要")
for m in range(1, 13):
    for c in ("flower", "veg", "fish", "fruit"):
        if not any(x.get("cat") == c and m in x.get("months", []) for x in sea):
            err(f"seasonal.json: {m}月の {c} が1件もありません")
dl = load("daily.json") or {}
SEAS = ("春", "夏", "秋", "冬", "新年")
for k, f in (("kigo", ("season", "name", "yomi", "one")), ("ku", ("season", "text", "author")), ("iro", ("season", "name", "yomi", "hex", "one"))):
    for x in dl.get(k, []):
        if any(not x.get(y) for y in f) or x.get("season") not in SEAS:
            err(f"daily.json {k}: 項目か季節が不正 {x}")
for x in dl.get("iro", []):
    if not re.match(r"#[0-9a-fA-F]{6}$", x.get("hex", "")):
        err(f"daily.json iro {x.get('name')}: hex は #rrggbb")
st = load("status.json") or {}
if not st.get("updated"):
    err("status.json: updated がありません")

if errors:
    print("NG:\n" + "\n".join(errors[:60]))
    sys.exit(1)
detail = sum(1 for k in kou if k.get("food"))
print(f"OK: 七十二候 {len(kou)}(詳しい中身 {detail}候)、旬と見頃 {len(sea)}件、歴史 {sum(len(v) for v in days.get('history', {}).values())}件、場所 {len(ids)}件")
