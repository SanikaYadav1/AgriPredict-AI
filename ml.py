"""RandomForest crop model + SHAP explanation. Train first: python train_ml.py"""
import os
F = ["Nitrogen", "Phosphorus", "Potassium", "Temperature", "Humidity", "pH", "Rainfall"]
def predict(i):
    if not os.path.exists("models/crop_rf.joblib"): return None
    import joblib
    m = joblib.load("models/crop_rf.joblib"); x = [[i["n"], i["p"], i["k"], i["temp"], i["hum"], i["ph"], i["rain"]]]
    pr = m.predict_proba(x)[0]; top = sorted(zip(m.classes_, pr), key=lambda z: -z[1])[:3]
    ci = list(m.classes_).index(top[0][0]); method = "feature importance"
    v = list(m.feature_importances_)
    try:
        import shap
        sv = shap.TreeExplainer(m).shap_values(x)
        v = list(sv[ci][0]) if isinstance(sv, list) else list(sv[0, :, ci]); method = "SHAP"
    except Exception: pass
    return dict(top=[(str(n), round(float(p) * 100, 1)) for n, p in top], method=method,
                contrib=sorted(((f, round(float(c), 3)) for f, c in zip(F, v)), key=lambda z: -abs(z[1])))
