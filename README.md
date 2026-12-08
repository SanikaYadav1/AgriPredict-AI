# AgriPredict AI – Complete Flask Project

## Run on Windows
1. Extract this ZIP.
2. Open the `agripredict` folder in VS Code.
3. Open Terminal in that folder.
4. Run: `py -m venv venv`
5. Activate: `venv\Scripts\activate`
6. Install core packages: `pip install flask reportlab pillow pandas scikit-learn joblib`
7. Run: `python app.py` (or double-click `run_windows.bat`).
8. Open `http://127.0.0.1:5000` in your browser.

## Included features
- Crop suitability ranking and Smart Farm Score
- Rule-based yield, revenue, cost, profit and ROI estimates
- Climate risk, irrigation and soil advice
- Crop comparison and What-if simulator
- SQLite analysis history and PDF report
- English, Marathi and Hindi interface labels
- Plant Doctor photo screening (vegetation/image-quality gate)
- AI Copilot (keyword/rule-based responses)
- Optional live weather lookup (internet required)
- Optional RandomForest crop classifier and SHAP explanation
- Optional TensorFlow plant disease model training

## Optional RandomForest crop model
Place a compatible Kaggle Crop Recommendation CSV at `data/Crop_recommendation.csv`. It must contain columns `N,P,K,temperature,humidity,ph,rainfall,label`. Install the packages above, then run `python train_ml.py`. The model is saved as `models/crop_rf.joblib`. Without this dataset/model, the app still runs its rule-based crop ranking.

## Optional Plant Doctor AI model
The basic photo screening works without TensorFlow, but it does not identify a disease. To train the optional model, place a folder-per-class PlantVillage dataset in `dataset/PlantVillage/` and include a `Not_a_plant` class. Install TensorFlow, then run `python train_plant.py`. Training data and TensorFlow are not included in this ZIP. Validate with real farm photos; screening is not a confirmed diagnosis.

## Important accuracy note
The yield/profit calculator in `engine.py` is a rule-based estimate using the values in `data/crops.csv`. Those values are illustrative/reference defaults, not a trained yield-forecasting model or guaranteed field outcomes. Replace them with verified local agriculture-university, government, soil-test and mandi data before presenting real-world estimates. The RandomForest model is a separate crop classifier and does not train the yield estimator.
