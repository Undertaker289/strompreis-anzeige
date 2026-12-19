"""Holt die Day-Ahead-Viertelstundenpreise (AT) für heute und morgen und schreibt preise.json."""
import collections, datetime as dt, http.client, json, sys, time, urllib.error, urllib.request
from zoneinfo import ZoneInfo

WIEN = ZoneInfo("Europe/Vienna")
PAUSEN = (15, 45, 90)  # Sekunden vor dem 2., 3. und 4. Versuch


def abrufen(tag):
    """Antwort von energy-charts.info; None, wenn es für den Tag noch keine Preise gibt (404)."""
    url = f"https://api.energy-charts.info/price?bzn=AT&start={tag}&end={tag}"
    for pause in (*PAUSEN, None):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "strompreis-anzeige"}), timeout=30) as r:
                return json.load(r)
        except (OSError, http.client.HTTPException, ValueError) as e:  # Zeitüberschreitung, Netz- oder Serverfehler, kaputte Antwort
            if isinstance(e, urllib.error.HTTPError):
                if e.code == 404:
                    return None
                if e.code != 429 and e.code < 500:
                    raise
            if pause is None:
                raise
            print(f"{tag}: {type(e).__name__}: {e}; neuer Versuch in {pause} s", flush=True)
            time.sleep(pause)


def vollstaendig(tage):
    """Stehen alle Viertelstunden dieser Tage schon in preise.json? (92/96/100 je nach Zeitumstellung)"""
    try:
        with open("preise.json", encoding="utf-8") as f:
            je_tag = collections.Counter(dt.datetime.fromtimestamp(t, WIEN).date() for t in json.load(f)["unix_seconds"])
    except (OSError, ValueError, KeyError):
        return False
    start = lambda d: dt.datetime.combine(d, dt.time(), WIEN).timestamp()
    return all(je_tag[d] == round((start(d + dt.timedelta(days=1)) - start(d)) / 900) for d in tage)


def main():
    heute = dt.datetime.now(WIEN).date()
    tage = (heute, heute + dt.timedelta(days=1))
    if vollstaendig(tage):
        print("Preise für heute und morgen sind schon vollständig")
        return
    werte, lizenz = {}, ""
    for tag in tage:
        d = abrufen(tag)
        if d is None:
            if tag == heute:
                sys.exit(f"{tag}: keine Preise erhalten")
            print(f"{tag}: noch keine Preise")
            continue
        neu = {t: p for t, p in zip(d["unix_seconds"], d["price"]) if p is not None}
        print(f"{tag}: {len(neu)} Werte")
        werte.update(neu)
        lizenz = d.get("license_info", lizenz)
    if not werte:
        sys.exit("Keine Preise erhalten")
    with open("preise.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"quelle": "energy-charts.info (Fraunhofer ISE)", "lizenz": lizenz, "einheit": "EUR/MWh netto",
                   "unix_seconds": sorted(werte), "price": [werte[t] for t in sorted(werte)]}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
