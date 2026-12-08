"""Plant Doctor gate + screening. Only crop/leaf photos are accepted; anything else is rejected with a reason.
Layer 1 (always on): readable image, size, vegetation-colour check.
Layer 2 (needs trained model): 'Not_a_plant' class + minimum confidence."""
import os
from PIL import Image, ImageFilter, ImageStat
MIN_CONF = 60.0      # % - below this the photo is treated as unsupported
MIN_GREEN = 0.18     # share of leaf-coloured pixels
def _reject(reason): return dict(status="rejected", ready=False, top5=[], warnings=[reason], note="This photo was not used. Upload a clear photo of a crop plant or leaf.")
def green_ratio(im):
    h = im.convert("HSV").resize((160, 160)); n = 0
    for hh, s, v in h.getdata():
        if 28 <= hh <= 100 and s >= 50 and v >= 50: n += 1
    return n / (160 * 160)
def screen(path):
    try:
        im = Image.open(path); im.load(); im = im.convert("RGB")
    except Exception: return _reject("This file is not a readable image (use JPG or PNG).")
    if min(im.size) < 150: return _reject("Image is too small. Use a closer, larger photo.")
    if green_ratio(im) < MIN_GREEN: return _reject("No crop or leaf detected in this photo. Take a close, well-lit photo of the plant or leaf.")
    g = im.convert("L"); warn = []
    if ImageStat.Stat(g).mean[0] < 60: warn.append("Photo is dark - retake in daylight.")
    if ImageStat.Stat(g.filter(ImageFilter.FIND_EDGES)).var[0] < 60: warn.append("Photo looks blurry - keep one leaf in focus.")
    out = dict(status="ok", ready=False, top5=[], warnings=warn, note="")
    mp, cp = "models/plant_model.h5", "models/classes.txt"
    if not (os.path.exists(mp) and os.path.exists(cp)):
        out.update(status="no_model", note="Plant photo accepted, but no disease model is installed yet (see README step 3). No disease result is shown."); return out
    try:
        import numpy as np
        from tensorflow.keras.models import load_model
        m = load_model(mp); classes = [c for c in open(cp).read().split("\n") if c]
        x = np.array(im.resize((224, 224)), dtype="float32")[None] / 255.0
        p = m.predict(x, verbose=0)[0]; idx = p.argsort()[::-1][:5]
        top = classes[idx[0]]
        if top.lower().startswith("not_a_plant") or p[idx[0]] * 100 < MIN_CONF:
            return _reject("The model is not confident this is a supported crop leaf. Retake a close photo of one leaf, or the crop may not be supported.")
        out.update(ready=True, top5=[(classes[j].replace("___", " - ").replace("_", " "), round(float(p[j]) * 100, 1)) for j in idx if not classes[j].lower().startswith("not_a_plant")])
        out["note"] = "AI disease screening, not a confirmed diagnosis. Real-field photos can be less accurate than lab-style images."
    except Exception as e: out.update(status="no_model", note=f"Model could not run: {e}")
    return out
