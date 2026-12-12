"""Holt die Day-Ahead-Viertelstundenpreise (AT) für heute und morgen und schreibt preise.json."""
import datetime as dt, json, sys, urllib.error, urllib.request
from zoneinfo import ZoneInfo

heute = dt.datetime.now(ZoneInfo("Europe/Vienna")).date()
werte, lizenz = {}, ""
for tag in (heute, heute + dt.timedelta(days=1)):
    url = f"https://api.energy-charts.info/price?bzn=AT&start={tag}&end={tag}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "strompreis-anzeige"}), timeout=60) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        if tag > heute and e.code == 404:
            print(f"{tag}: noch keine Preise")
            continue
        raise
    neu = {t: p for t, p in zip(d["unix_seconds"], d["price"]) if p is not None}
    print(f"{tag}: {len(neu)} Werte")
    werte.update(neu)
    lizenz = d.get("license_info", lizenz)
if not werte:
    sys.exit("Keine Preise erhalten")
with open("preise.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump({"quelle": "energy-charts.info (Fraunhofer ISE)", "lizenz": lizenz, "einheit": "EUR/MWh netto",
               "unix_seconds": sorted(werte), "price": [werte[t] for t in sorted(werte)]}, f, ensure_ascii=False)
