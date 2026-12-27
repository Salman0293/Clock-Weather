import json, urllib.request, datetime

LEAGUES = [
    ("eng.1", "Premier League"),
    ("uefa.champions", "Champions League"),
    ("uefa.europa", "Europa League"),
    ("uefa.europa.conf", "Conference League"),
]

today = datetime.date.today()
rng = (today - datetime.timedelta(days=1)).strftime("%Y%m%d") + "-" + (today + datetime.timedelta(days=3)).strftime("%Y%m%d")

events, ok = [], 0
for code, name in LEAGUES:
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/scoreboard?limit=100&dates={rng}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        print("FAILED", code, e)
        continue
    ok += 1
    for ev in data.get("events", []):
        try:
            c = ev["competitions"][0]
            home = [x for x in c["competitors"] if x["homeAway"] == "home"][0]
            away = [x for x in c["competitors"] if x["homeAway"] == "away"][0]
            events.append({
                "c": code,
                "t": ev["date"],
                "h": home["team"].get("shortDisplayName") or home["team"]["displayName"],
                "a": away["team"].get("shortDisplayName") or away["team"]["displayName"],
                "hs": home.get("score"),
                "as": away.get("score"),
                "st": ev["status"]["type"]["state"],
                "dt": ev["status"]["type"].get("shortDetail", ""),
            })
        except Exception as e:
            print("skip event", e)
    print(code, "ok", len(data.get("events", [])), "events")

if ok == 0:
    raise SystemExit("All requests failed")

out = {"updated": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), "events": events}
with open("fixtures.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False)
