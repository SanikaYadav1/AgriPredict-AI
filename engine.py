"""Decision-support engine. Rule-based & explainable.
NOTE: crop numbers below are illustrative defaults - replace with your dataset / agri-university values."""
CROPS = {  # t=temp C, r=rain mm/season, ph, n/p/k kg/ha, h=humidity %, y=yield qtl/acre, cost=Rs/acre, price=Rs/qtl, w=water need 1-3
 "Rice":     dict(t=(22,32), r=(1000,2000), ph=(5.5,7.0), n=(80,120), p=(30,60), k=(30,60), h=(70,90), y=20, cost=28000, price=2300, w=3),
 "Wheat":    dict(t=(12,25), r=(400,800),   ph=(6.0,7.5), n=(80,120), p=(40,60), k=(30,50), h=(50,70), y=16, cost=22000, price=2275, w=2),
 "Maize":    dict(t=(21,30), r=(500,900),   ph=(5.8,7.0), n=(80,120), p=(40,60), k=(30,50), h=(55,75), y=22, cost=20000, price=2090, w=2),
 "Cotton":   dict(t=(21,35), r=(600,1000),  ph=(6.0,8.0), n=(80,120), p=(30,50), k=(30,50), h=(50,75), y=8,  cost=38000, price=7000, w=2),
 "Soybean":  dict(t=(20,30), r=(600,1000),  ph=(6.0,7.5), n=(20,40),  p=(40,60), k=(30,50), h=(60,80), y=9,  cost=18000, price=4600, w=2),
 "Tomato":   dict(t=(18,30), r=(600,1100),  ph=(6.0,7.0), n=(100,150),p=(50,80), k=(60,100),h=(50,70), y=100,cost=85000, price=1200, w=2),
 "Onion":    dict(t=(13,28), r=(650,750),   ph=(6.0,7.5), n=(80,120), p=(40,60), k=(50,80), h=(60,70), y=90, cost=70000, price=1300, w=2),
 "Sugarcane":dict(t=(20,35), r=(1100,1800), ph=(6.5,8.0), n=(120,250),p=(50,80), k=(60,100),h=(70,85), y=400,cost=90000, price=350,  w=3),
}
import csv, os
def _load(path="data/crops.csv"):
    """If data/crops.csv exists it overrides CROPS - edit that file with real values (no code change needed)."""
    if not os.path.exists(path): return
    CROPS.clear()
    for r in csv.DictReader(open(path, encoding="utf-8")):
        g = lambda a: (float(r[a+"_lo"]), float(r[a+"_hi"]))
        CROPS[r["crop"]] = dict(t=g("t"), r=g("r"), ph=g("ph"), n=g("n"), p=g("p"), k=g("k"), h=g("h"), y=float(r["yield_q"]), cost=float(r["cost"]), price=float(r["price"]), w=int(r["w"]))
_load()
def _s(v, lo, hi):
    if lo <= v <= hi: return 1.0
    d = lo - v if v < lo else v - hi
    return max(0.0, 1 - d / ((hi - lo) or 1))
def crop_scores(i, c):
    d = CROPS[c]
    return {k: _s(i[k2], *d[k]) for k, k2 in [("t","temp"),("r","rain"),("ph","ph"),("n","n"),("p","p"),("k","k"),("h","hum")]}
LABEL = {"t":"temperature","r":"rainfall","ph":"pH","n":"nitrogen","p":"phosphorus","k":"potassium","h":"humidity"}
def analyze(i, c):
    d, s = CROPS[c], crop_scores(i, c)
    suit = sum(s.values()) / len(s) * 100
    soil = (s["n"]+s["p"]+s["k"]+s["ph"]) / 4 * 100
    climate = (s["t"]+s["r"]+s["h"]) / 3 * 100
    water = s["r"] * 100
    # climate risk
    heat = min(100, max(0, (i["temp"] - d["t"][1]) * 15))
    drought = min(100, max(0, (d["r"][0] - i["rain"]) / d["r"][0] * 200))
    flood = min(100, max(0, (i["rain"] - d["r"][1]) / d["r"][1] * 200))
    disease = 70 if (i["hum"] > 80 and 20 <= i["temp"] <= 30) else (35 if i["hum"] > 70 else 10)
    risk = round(0.25*heat + 0.3*drought + 0.15*flood + 0.3*disease)
    # yield & money
    y = d["y"] * (0.4 + 0.6 * suit / 100) * (1 - risk / 300)
    price = i.get("price") or d["price"]
    rev, cost = y * price, d["cost"]
    profit = rev - cost
    roi = profit / cost * 100
    profit_pot = max(0, min(100, 50 + roi / 2))
    need = max(0, d["r"][0] - i["rain"])
    irrig = "High" if need > 200 or d["w"] == 3 and need > 0 else "Medium" if need > 0 else "Low"
    good = [LABEL[k] for k, v in s.items() if v >= .9]; bad = [LABEL[k] for k, v in s.items() if v < .6]
    why = f"{c} suits your farm because " + (", ".join(good) if good else "few conditions") + " match(es) the crop."
    if bad: why += " Watch out: " + ", ".join(bad) + " is/are far from ideal."
    warn = [x for x, v in [("High temperature", heat > 30), ("Low rainfall", drought > 30), ("Excess rainfall", flood > 30), ("Disease-favouring weather", disease >= 70)] if v]
    level = "HIGH" if risk >= 55 else "MODERATE" if risk >= 30 else "LOW"
    farm = round((suit + soil + climate + water + (100 - risk) + profit_pot) / 6)
    return dict(crop=c, suit=round(suit), soil=round(soil), climate=round(climate), water=round(water), risk=risk, level=level,
        heat=round(heat), drought=round(drought), flood=round(flood), disease=disease, yield_q=round(y,1), price=price,
        revenue=round(rev), cost=cost, profit=round(profit), roi=round(roi), breakeven=round(cost / y) if y else 0,
        profit_pot=round(profit_pot), irrigation=irrig, need_mm=round(need), why=why, warnings=warn, farm_score=farm,
        importance=sorted(((LABEL[k], round(v*100)) for k, v in s.items()), key=lambda x: x[1]))
def soil_advice(i):
    a = []
    if i["n"] < 60: a.append("Nitrogen looks low - consider organic manure or a split nitrogen dose as per local guidance.")
    if i["p"] < 25: a.append("Phosphorus looks low - consider phosphate sources per soil-test recommendation.")
    if i["k"] < 30: a.append("Potassium looks low - consider potash per soil-test recommendation.")
    if i["ph"] < 5.5: a.append("Soil is acidic - liming is commonly considered.")
    elif i["ph"] > 8.0: a.append("Soil is alkaline - gypsum / organic matter are commonly considered.")
    return a or ["NPK and pH look acceptable. Confirm with a lab soil test."]
def rank(i): return sorted((analyze(i, c) for c in CROPS), key=lambda r: -r["farm_score"])
def what_if(i, c, rain_pct=0, temp_d=0, fert_pct=0, price_pct=0):
    j = dict(i, rain=i["rain"]*(1+rain_pct/100), temp=i["temp"]+temp_d, price=(i.get("price") or CROPS[c]["price"])*(1+price_pct/100))
    for k in "npk": j[k] = i[k]*(1+fert_pct/100)
    b, n = analyze(i, c), analyze(j, c)
    act = "Conditions look manageable." if n["risk"] < 30 else "Plan irrigation/mulching and monitor closely." if n["drought"] > 30 else "Improve drainage and scout for disease." if n["flood"] > 30 or n["disease"] >= 70 else "Review inputs with your local agriculture officer."
    return dict(base=b, new=n, d_yield=round(n["yield_q"]-b["yield_q"],1), d_profit=n["profit"]-b["profit"], d_risk=n["risk"]-b["risk"], action=act)
def fuse(i, disease):
    """Photo + farm data fusion: photo result x weather."""
    if not disease or disease.lower() == "healthy": return None
    humid = i["hum"] > 75; warm = 18 <= i["temp"] <= 30
    lvl = "HIGH" if humid and warm else "MODERATE" if humid or warm else "LOW"
    return dict(disease=disease, level=lvl, text=f"Photo screening suggests possible {disease}. Humidity {i['hum']}% and temperature {i['temp']}C are {'favourable' if humid and warm else 'partly favourable' if humid or warm else 'not very favourable'} for disease spread. Inspect affected leaves and follow crop-management guidance from your local agriculture office.")
