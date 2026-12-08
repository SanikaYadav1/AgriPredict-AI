import json, sqlite3, os, io, datetime
from flask import Flask, render_template, request, redirect, session, send_file, url_for
from engine import CROPS, rank, analyze, soil_advice, what_if, fuse
from i18n import tr
import plant, ml, re, json as _j, urllib.request, urllib.parse
app = Flask(__name__); app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me"); app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024; DB = "history.db"
def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, ts TEXT, loc TEXT, inp TEXT, crop TEXT, score INT, profit INT, photo TEXT)")
    return c
@app.context_processor
def ctx(): return dict(t=tr(session.get("lang", "en")), lang=session.get("lang", "en"))
@app.route("/lang/<l>")
def lang(l): session["lang"] = l if l in ("en", "mr", "hi") else "en"; return redirect(request.referrer or "/")
@app.route("/")
def index(): return render_template("index.html", crops=CROPS)
def read(f):
    return dict(temp=float(f["temp"]), rain=float(f["rain"]), hum=float(f["hum"]), ph=float(f["ph"]), n=float(f["n"]), p=float(f["p"]), k=float(f["k"]))
@app.route("/analyze", methods=["POST"])
def do_analyze():
    f = request.form; i = read(f); ranked = rank(i); crop = f.get("crop") or ranked[0]["crop"]
    loc = ", ".join(x for x in [f.get("village"), f.get("taluka"), f.get("district"), f.get("state")] if x)
    photo = ""
    up = request.files.get("photo")
    if up and up.filename:
        path = os.path.join("uploads", datetime.datetime.now().strftime("%Y%m%d%H%M%S") + os.path.splitext(up.filename)[1].lower()[:5]); up.save(path)
        res = plant.screen(path); photo = json.dumps(res)
    a = analyze(i, crop)
    c = db(); cur = c.execute("INSERT INTO runs(ts,loc,inp,crop,score,profit,photo) VALUES(?,?,?,?,?,?,?)",
        (datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), loc, json.dumps(i), crop, a["farm_score"], a["profit"], photo)); c.commit()
    return redirect(url_for("result", rid=cur.lastrowid))
def load(rid):
    r = db().execute("SELECT * FROM runs WHERE id=?", (rid,)).fetchone()
    i = json.loads(r["inp"]); photo = json.loads(r["photo"]) if r["photo"] else None
    top = photo["top5"][0][0] if photo and photo.get("top5") else None
    return r, i, photo, dict(a=analyze(i, r["crop"]), ranked=rank(i)[:4], soil=soil_advice(i), fusion=fuse(i, top.split(" - ")[-1] if top else None), ml=ml.predict(i))
@app.route("/result/<int:rid>", methods=["GET", "POST"])
def result(rid):
    r, i, photo, d = load(rid); w = None
    if request.method == "POST":
        g = lambda k: float(request.form.get(k) or 0)
        w = what_if(i, r["crop"], g("rain_pct"), g("temp_d"), g("fert_pct"), g("price_pct"))
    return render_template("result.html", r=r, i=i, photo=photo, w=w, **d)
@app.route("/plant", methods=["GET", "POST"])
def plant_page():
    res = None
    if request.method == "POST" and request.files.get("photo"):
        p = os.path.join("uploads", "tmp" + os.path.splitext(request.files["photo"].filename)[1].lower()[:5]); request.files["photo"].save(p); res = plant.screen(p)
    return render_template("plant.html", res=res)
@app.route("/history")
def history(): return render_template("history.html", rows=db().execute("SELECT * FROM runs ORDER BY id DESC").fetchall())
@app.route("/report/<int:rid>")
def report(rid):
    from reportlab.lib.pagesizes import A4; from reportlab.pdfgen import canvas
    r, i, photo, d = load(rid); a = d["a"]; buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=A4); y = 800
    def line(s, sz=10, dy=16):
        nonlocal y; c.setFont("Helvetica", sz); c.drawString(50, y, s[:105]); y -= dy
    line("AgriPredict AI - Farming Report", 16, 26); line(f"{r['ts']}   Location: {r['loc'] or '-'}")
    line(f"Inputs: temp {i['temp']}C, rain {i['rain']}mm, humidity {i['hum']}%, pH {i['ph']}, N-P-K {i['n']}-{i['p']}-{i['k']}", dy=24)
    line(f"Selected crop: {a['crop']}   Smart Farm Score: {a['farm_score']}/100", 12, 22)
    for k in ("suit", "soil", "climate", "water", "profit_pot"): line(f"  {k}: {a[k]}/100")
    line(f"  Risk: {a['level']} ({a['risk']}/100) {', '.join(a['warnings'])}", dy=22)
    line(f"Yield ~{a['yield_q']} qtl/acre | Revenue Rs {a['revenue']} | Cost Rs {a['cost']} | Profit Rs {a['profit']} | ROI {a['roi']}% | Break-even Rs {a['breakeven']}/qtl", dy=22)
    line("Why: " + a["why"], dy=22)
    line("Soil advice:"); [line("  - " + s) for s in d["soil"]]
    line(f"Irrigation priority: {a['irrigation']} (rain deficit ~{a['need_mm']} mm)", dy=22)
    if photo and photo.get("top5"): line("Photo screening: " + ", ".join(f"{n} {p}%" for n, p in photo["top5"][:3]))
    if d["fusion"]: line(d["fusion"]["text"])
    line("Decision-support only. Not guaranteed results. Consult your local agriculture officer.", 8)
    c.save(); buf.seek(0); return send_file(buf, mimetype="application/pdf", download_name=f"agripredict_{rid}.pdf")

@app.route("/weather")
def weather():
    """Live weather via Open-Meteo (free, no key). Needs internet on the server."""
    try:
        get = lambda u: _j.load(urllib.request.urlopen(u, timeout=8))
        g = get("https://geocoding-api.open-meteo.com/v1/search?count=1&name=" + urllib.parse.quote(request.args.get("place", "")))["results"][0]
        w = get(f"https://api.open-meteo.com/v1/forecast?latitude={g['latitude']}&longitude={g['longitude']}&current=temperature_2m,relative_humidity_2m&daily=precipitation_sum&forecast_days=7")
        return dict(place=f"{g['name']}, {g.get('admin1','')}", temp=w["current"]["temperature_2m"], hum=w["current"]["relative_humidity_2m"], rain7=round(sum(x or 0 for x in w["daily"]["precipitation_sum"]), 1))
    except Exception as e: return dict(error="Could not fetch weather (check internet / place name)."), 502
def copilot_answer(q):
    r = db().execute("SELECT * FROM runs ORDER BY id DESC LIMIT 1").fetchone(); ql = q.lower()
    has = lambda *w: any(x in ql for x in w)
    m = re.search(r"ph\D{0,6}(\d+(?:\.\d+)?)", ql)
    if m and r is None: return "Soil pH " + m.group(1) + ": " + " ".join(soil_advice(dict(n=90, p=45, k=40, ph=float(m.group(1)))))
    if r is None: return "Please run a farm analysis first (home page) so I can answer using your field data."
    i = json.loads(r["inp"]); rk = rank(i)
    if m: return f"With pH {m.group(1)}: " + " ".join(soil_advice(dict(i, ph=float(m.group(1)))))
    if has("rain", "पाऊस", "वर्षा", "what if"):
        p = re.search(r"(\d+)\s*%", ql); pct = -(float(p.group(1)) if p else 20) if has("less", "decrease", "कमी", "घट") or not p else float(p.group(1))
        w = what_if(i, r["crop"], pct); return f"If rainfall changes {pct:+.0f}% for {r['crop']}: yield {w['d_yield']:+} qtl/acre, profit Rs {w['d_profit']:+}, risk {w['d_risk']:+} pts. {w['action']}"
    if has("profit", "नफा", "मुनाफा"): b = max(rk, key=lambda x: x["profit"]); return f"Highest estimated profit here: {b['crop']} (Rs {b['profit']}/acre, risk {b['level']}). It is an estimate, not a guarantee."
    if has("spot", "disease", "leaf", "leaves", "डाग", "रोग", "धब्बे", "पान"): return "Spots can have many causes. Upload a clear leaf photo in Plant Doctor for screening, and show the plant to your local agriculture officer before treating."
    if has("which crop", "grow", "कोणते पीक", "कौन सी फसल", "पीक", "फसल"): return "Best-fit crops for your field: " + ", ".join(f"{x['crop']} ({x['farm_score']})" for x in rk[:3])
    return "Try: 'Which crop should I grow?', 'Which crop gives better profit?', 'What if rainfall decreases 20%?', 'My soil pH is 8.1', 'My tomato leaves have spots'."
@app.route("/copilot", methods=["GET", "POST"])
def copilot():
    q = request.form.get("q", "").strip(); return render_template("copilot.html", q=q, a=copilot_answer(q) if q else None)
if __name__ == "__main__":
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("models", exist_ok=True)
    app.run(debug=True, use_reloader=False)
