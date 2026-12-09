"""
CariesGuard AI - Prediction Service Layer

Encapsulates machine learning model loading, feature extraction,
structural skip handling, and inference execution.
"""

from pathlib import Path
import os
import re
import logging
import numpy as np
import pandas as pd
import joblib
from django.conf import settings

logger = logging.getLogger(__name__)

# Singleton in-memory model cache
_CACHED_MODEL = None
_MODEL_PATH = None


def resolve_model_path():
    """
    Resolve the model path relative to the current project root:
    E:\Projects\CarriesGuard\models\best_caries_model.joblib
    """
    global _MODEL_PATH
    if _MODEL_PATH and os.path.exists(_MODEL_PATH):
        return _MODEL_PATH

    # 1. From Django settings if configured
    if hasattr(settings, 'CARIES_MODEL_PATH') and os.path.exists(settings.CARIES_MODEL_PATH):
        _MODEL_PATH = Path(settings.CARIES_MODEL_PATH).resolve()
        return _MODEL_PATH

    # 2. Relative to this file: backend/prediction/services.py -> backend -> project_root -> models
    project_root = Path(__file__).resolve().parent.parent.parent
    candidate = project_root / 'models' / 'best_caries_model.joblib'
    if candidate.exists():
        _MODEL_PATH = candidate.resolve()
        return _MODEL_PATH

    # 3. Environment variable override
    env_path = os.environ.get('CARIES_MODEL_PATH')
    if env_path and os.path.exists(env_path):
        _MODEL_PATH = Path(env_path).resolve()
        return _MODEL_PATH

    return None


def get_model():
    """
    Load the trained machine learning model pipeline and cache it in memory.
    Avoids reloading from disk on each request.
    """
    global _CACHED_MODEL
    if _CACHED_MODEL is not None:
        return _CACHED_MODEL

    model_path = resolve_model_path()
    if not model_path or not os.path.exists(model_path):
        logger.error(f"Trained model not found at resolved path: {model_path}")
        return None

    try:
        logger.info(f"Loading CariesGuard AI model from: {model_path}")
        _CACHED_MODEL = joblib.load(model_path)
        return _CACHED_MODEL
    except Exception as e:
        logger.error(f"Failed to load CariesGuard AI model: {e}", exc_info=True)
        return None


def _parse_numeric(val, default=np.nan, min_val=None, max_val=None):
    """Safely parse a numerical value with optional bounds."""
    if val is None or val == '' or str(val).lower() in ['none', 'null', 'nan']:
        return default
    try:
        f = float(val)
        if min_val is not None and f < min_val:
            return default
        if max_val is not None and f > max_val:
            return default
        return f
    except (ValueError, TypeError):
        # Extract leading numeric digits if string like '25 Years'
        match = re.search(r'(\d+(\.\d+)?)', str(val))
        if match:
            f = float(match.group(1))
            if (min_val is None or f >= min_val) and (max_val is None or f <= max_val):
                return f
        return default


def _parse_gender(val):
    """
    Normalize gender to NHANES numeric coding:
    1.0 = Male
    2.0 = Female
    """
    if val is None:
        return 1.0
    s = str(val).strip().lower()
    if s in ['2', '2.0', 'female', 'f', 'woman', 'girl']:
        return 2.0
    elif s in ['1', '1.0', 'male', 'm', 'man', 'boy']:
        return 1.0
    return 1.0


def _map_frontend_visit_to_ohq030(visit_freq):
    """
    Map React frontend dentalVisitFrequency to NHANES OHQ030 code:
    1 = 6 months or less
    2 = More than 6 months, but not more than 1 year ago
    3 = More than 1 year, but not more than 2 years ago
    4 = More than 2 years, but not more than 3 years ago
    5 = More than 3 years, but not more than 5 years ago
    6 = More than 5 years ago
    7 = Never have been
    """
    if not visit_freq:
        return 1.0
    s = str(visit_freq).lower()
    if s == 'every_6m':
        return 1.0
    elif s == 'annually':
        return 2.0
    elif s == 'less_annual':
        return 4.0
    elif s == 'emergency':
        return 6.0
    elif s == 'never':
        return 7.0
    return 1.0


def _derive_ohq845(data):
    """
    Derive self-rated oral health condition (OHQ845: 1=Excellent, 2=Very good, 3=Good, 4=Fair, 5=Poor)
    if direct OHQ845 is not supplied.
    """
    if 'OHQ845' in data and data['OHQ845'] is not None:
        val = _parse_numeric(data['OHQ845'], default=3.0)
        if 1.0 <= val <= 5.0 or val in [7.0, 9.0]:
            return val

    # Derive from frontend conditions, symptoms, and visit frequency
    conditions = data.get('conditions', [])
    if isinstance(conditions, str):
        conditions = [conditions]

    has_active_symptoms = any(c in conditions for c in ['cavities', 'sensitivity', 'gum_disease'])
    visit = str(data.get('dentalVisitFrequency', '')).lower()

    if visit == 'emergency' and has_active_symptoms:
        return 5.0  # Poor
    elif has_active_symptoms or visit in ['emergency', 'less_annual']:
        return 4.0  # Fair
    elif 'none' in conditions and visit == 'every_6m':
        return 2.0  # Very Good
    return 3.0  # Good (baseline median)


def extract_model_features(input_data):
    """
    Converts raw incoming request JSON (whether direct NHANES fields or
    friendly React frontend fields) into the exact 8-feature DataFrame expected
    by the trained pipeline.

    Preserves NHANES top-coding (age capped at 80 years) and structural skips
    (OHQ033 set to np.nan when OHQ030 == 7).
    """
    # 1. RIDAGEYR (Age in years, numeric, top-coded at 80 years in NHANES)
    raw_age = input_data.get('RIDAGEYR', input_data.get('age'))
    age = _parse_numeric(raw_age, default=25.0, min_val=1.0, max_val=120.0)
    if age > 80.0:
        age = 80.0  # Align strictly with NHANES top-coding protocol

    # 2. RIAGENDR (Gender: 1.0=Male, 2.0=Female)
    raw_gender = input_data.get('RIAGENDR', input_data.get('gender'))
    gender = _parse_gender(raw_gender)

    # 3. DMDHHSIZ (Household size: 1.0 - 7.0, where 7 = 7 or more)
    raw_hhsiz = input_data.get('DMDHHSIZ', input_data.get('household_size', input_data.get('householdSize')))
    hhsiz = _parse_numeric(raw_hhsiz, default=3.0, min_val=1.0, max_val=7.0)

    # 4. INDFMPIR (Ratio of family income to poverty: 0.0 - 5.0, or np.nan for median imputation)
    raw_pir = input_data.get('INDFMPIR', input_data.get('poverty_ratio', input_data.get('incomePovertyRatio')))
    pir = _parse_numeric(raw_pir, default=np.nan, min_val=0.0, max_val=5.0)

    # 5. OHQ030 (Time since last dental visit: 1-7, 77, 99)
    if 'OHQ030' in input_data and input_data['OHQ030'] is not None:
        ohq030 = _parse_numeric(input_data['OHQ030'], default=1.0)
    else:
        ohq030 = _map_frontend_visit_to_ohq030(input_data.get('dentalVisitFrequency'))

    # 6. OHQ033 (Reason for last dental visit: 1-5, 7, 9, or np.nan)
    if 'OHQ033' in input_data and input_data['OHQ033'] is not None:
        ohq033 = _parse_numeric(input_data['OHQ033'], default=np.nan)
    else:
        # Derive reason if visit frequency was emergency
        visit_freq = str(input_data.get('dentalVisitFrequency', '')).lower()
        if visit_freq == 'emergency':
            ohq033 = 3.0  # Something bothering or hurting
        elif visit_freq in ['every_6m', 'annually']:
            ohq033 = 1.0  # Routine check-up/cleaning
        else:
            ohq033 = np.nan

    # 7. OHQ770 (Inability to get dental care past year: 1=Yes, 2=No, 7, 9, or np.nan)
    if 'OHQ770' in input_data and input_data['OHQ770'] is not None:
        raw_770 = input_data['OHQ770']
        if str(raw_770).strip().lower() in ['yes', '1', '1.0', 'true']:
            ohq770 = 1.0
        elif str(raw_770).strip().lower() in ['no', '2', '2.0', 'false']:
            ohq770 = 2.0
        else:
            ohq770 = _parse_numeric(raw_770, default=np.nan)
    else:
        # If unable to visit or barriers indicated
        visit_freq = str(input_data.get('dentalVisitFrequency', '')).lower()
        if visit_freq == 'emergency':
            ohq770 = 1.0
        elif visit_freq in ['every_6m', 'annually', 'less_annual']:
            ohq770 = 2.0
        else:
            ohq770 = np.nan

    # 8. OHQ845 (Self-rated condition of teeth/gums: 1-5, 7, 9)
    if 'OHQ845' in input_data and input_data['OHQ845'] is not None:
        ohq845 = _parse_numeric(input_data['OHQ845'], default=3.0)
    else:
        ohq845 = _derive_ohq845(input_data)

    # Enforce structural skip logic from official NHANES protocol:
    # If participant has NEVER visited a dentist (OHQ030 == 7),
    # OHQ033 is strictly skipped (NaN).
    if ohq030 == 7.0:
        ohq033 = np.nan
        # Preserve OHQ770 if explicitly answered; if not provided, leave as NaN
        if 'OHQ770' not in input_data or input_data['OHQ770'] is None:
            ohq770 = np.nan

    # Construct exact 8-feature DataFrame in required schema
    feature_dict = {
        'RIDAGEYR': age,
        'RIAGENDR': gender,
        'DMDHHSIZ': hhsiz,
        'INDFMPIR': pir,
        'OHQ030': ohq030,
        'OHQ033': ohq033,
        'OHQ770': ohq770,
        'OHQ845': ohq845
    }

    feature_df = pd.DataFrame([feature_dict])
    return feature_df


def predict_caries(input_data):
    """
    Executes inference using the fitted scikit-learn pipeline.

    Returns:
        tuple: (success: bool, result_or_error: dict)
    """
    model = get_model()
    if model is None:
        return False, {
            "error": "Model artifact unavailable",
            "message": "The CariesGuard AI model (models/best_caries_model.joblib) could not be loaded."
        }

    try:
        # 1. Transform input into 8-feature DataFrame
        feature_df = extract_model_features(input_data)

        # 2. Execute full preprocessing pipeline + Logistic Regression classifier
        predicted_class = int(model.predict(feature_df)[0])
        probabilities = model.predict_proba(feature_df)[0]

        prob_no_caries = float(probabilities[0])
        prob_caries = float(probabilities[1])

        # Validate probability range
        prob_caries = max(0.0, min(1.0, prob_caries))
        prob_no_caries = max(0.0, min(1.0, prob_no_caries))

        # Explicit label distinguishing untreated coronal caries presence
        if predicted_class == 1:
            prediction_label = "Existing untreated coronal caries identified"
        else:
            prediction_label = "No untreated coronal caries identified"

        # Clean features for JSON compliance (NaN -> None)
        raw_features = feature_df.to_dict(orient='records')[0]
        sanitized_features = {
            k: (None if pd.isna(v) else v)
            for k, v in raw_features.items()
        }

        # Build response adhering strictly to scientific limitations
        response_payload = {
            "predicted_class": predicted_class,
            "prediction_label": prediction_label,
            "caries_probability": round(prob_caries, 4),
            "no_caries_probability": round(prob_no_caries, 4),
            "probability_percentage": round(prob_caries * 100, 1),
            "model_version": "CariesGuard-LR-v1.0 (NHANES 2017-2018)",
            "features_used": sanitized_features,
            "disclaimer": {
                "dataset_source": "CDC NHANES 2017–2018 cross-sectional dental examination and questionnaire data.",
                "scope_of_model": "This model identifies statistical patterns associated with existing untreated coronal caries at the time of examination.",
                "nature_of_estimate": "This is a research-based screening estimate, NOT a prediction of future cavity development and NOT a clinical diagnosis.",
                "professional_exam_notice": "This digital screening tool cannot replace an in-person visual, tactile, and radiographic examination by a licensed dental professional.",
                "error_limitations": "Statistical classification models have inherent limitations and may produce false positive or false negative results."
            }
        }

        return True, response_payload

    except Exception as e:
        logger.error(f"Inference error during caries prediction: {e}", exc_info=True)
        return False, {
            "error": "Inference execution error",
            "message": str(e)
        }

