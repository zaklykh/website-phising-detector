import os
import json
import joblib
import pandas as pd
from django.conf import settings
from django.shortcuts import render
from .feature_extractor import extract_url_features, FEATURE_COLUMNS
from .ai_explainer import explain_url


MODEL_PATH = os.path.join(settings.BASE_DIR, "model", "phishing_model.pkl")
METRICS_PATH = os.path.join(settings.BASE_DIR, "model", "metrics.json")

# Load model sekali saat server Django menyala
model = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None
metrics = None
if os.path.exists(METRICS_PATH):
    with open(METRICS_PATH, "r") as f:
        metrics = json.load(f)

def index(request):
    context = {
        "metrics": metrics,
        "result": None,
        "url_input": "",
        "features": None,
        "explanation": None,
        "error": None,
    }

    if model is None:
        context["error"] = "Model belum ditemukan. Jalankan `python train_model.py` terlebih dahulu."
        return render(request, "index.html", context)

    if request.method == "POST":
        url_input = request.POST.get("url", "").strip()
        context["url_input"] = url_input

        if not url_input:
            context["error"] = "Silakan masukkan URL terlebih dahulu."
        else:
            features = extract_url_features(url_input)
            df_input = pd.DataFrame([features])[FEATURE_COLUMNS]

            prediction = model.predict(df_input)[0]
            proba = model.predict_proba(df_input)[0]

            context["result"] = {
                "is_phishing": bool(prediction == 1),
                "label": "PHISHING (Berbahaya)" if prediction == 1 else "LEGITIMATE (Aman)",
                "confidence": round(proba[1] * 100, 2) if prediction == 1 else round(proba[0] * 100, 2),
            }
            context["features"] = features

            # Penjelasan singkat dari AI (None kalau key kosong atau API gagal)
            context["explanation"] = explain_url(
                url_input,
                context["result"]["label"],
                context["result"]["confidence"],
                features,
            )

    return render(request, "index.html", context)