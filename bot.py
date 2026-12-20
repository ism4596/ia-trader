import json, os, urllib.request

SYMBOL = "BTCUSDT"
FEE = 0.001
STOP = 0.03
MORT = 1.0

def get(url):
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.load(r)

def ema(vals, n):
    k = 2 / (n + 1)
    e = vals[0]
    for v in vals[1:]:
        e = v * k + e * (1 - k)
    return e

if os.path.exists("etat.json"):
    s = json.load(open("etat.json"))
else:
    s = {"cash": 15.0, "qty": 0.0, "stop": 0.0, "vivant": True}

if s["vivant"]:
    url = f"https://data-api.binance.vision/api/v3/klines?symbol={SYMBOL}&interval=1h&limit=100"
    closes = [float(c[4]) for c in get(url)]
    prix = closes[-1]
    e20, e50 = ema(closes, 20), ema(closes, 50)
    action = ""
    if s["qty"] == 0:
        if e20 > e50 and prix > e20:
            s["qty"] = s["cash"] * (1 - FEE) / prix
            s["cash"] = 0.0
            s["stop"] = prix * (1 - STOP)
            action = f"ACHAT a {prix:.0f}"
    else:
        s["stop"] = max(s["stop"], prix * (1 - STOP))
        if prix <= s["stop"] or e20 < e50:
            s["cash"] = s["qty"] * prix * (1 - FEE)
            s["qty"] = 0.0
            action = f"VENTE a {prix:.0f}"
    valeur = s["cash"] + s["qty"] * prix
    if valeur <= MORT:
        s["vivant"] = False
        action += " L'IA est morte."
    ligne = f"Prix {prix:.0f} | EMA20 {e20:.0f} | EMA50 {e50:.0f} | Valeur {valeur:.2f} $ {action}"
    print(ligne)
    open("journal.txt", "a").write(ligne + "\n")
    json.dump(s, open("etat.json", "w"))
