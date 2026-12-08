# Optional ML crop classifier. Add Kaggle Crop_recommendation.csv to data/ first.
# Required columns: N,P,K,temperature,humidity,ph,rainfall,label
from pathlib import Path
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

DATA = Path("data/Crop_recommendation.csv")
MODEL_DIR = Path("models")
MODEL_DIR.mkdir(exist_ok=True)
if not DATA.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA}. Add the Crop Recommendation CSV first.")
d = pd.read_csv(DATA)
cols = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
missing = [c for c in cols + ["label"] if c not in d.columns]
if missing:
    raise ValueError("CSV is missing columns: " + ", ".join(missing))
X = d[cols].values
y = d["label"]
Xt, Xv, yt, yv = train_test_split(X, y, test_size=.2, random_state=42, stratify=y)
m = RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1).fit(Xt, yt)
print("Validation accuracy:", round(m.score(Xv, yv), 3))
joblib.dump(m, MODEL_DIR / "crop_rf.joblib")
print("Saved model to models/crop_rf.joblib")
