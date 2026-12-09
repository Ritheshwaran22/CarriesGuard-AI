# CariesGuard AI — Django REST API Backend Integration Report

**Date:** November 2026  
**Project Workspace:** `E:\Projects\CarriesGuard`  
**Backend Directory:** `E:\Projects\CarriesGuard\backend`  
**Trained Model:** `E:\Projects\CarriesGuard\models\best_caries_model.joblib`  
**Framework:** Django 5.2.17 & Django REST Framework 3.18.0  
**Integration Status:** Complete, Verified, All Unit & API Tests Passing (13/13 OK)  

---

## 1. Backend Folder Structure

The backend has been created as an independent, clean Django project inside `backend/`:

```
E:\Projects\CarriesGuard\backend\
├── manage.py                          # Django management CLI
├── db.sqlite3                         # SQLite development database
├── cariesguard_backend\               # Core Django project configuration
│   ├── __init__.py
│   ├── settings.py                    # CORS, DRF, app registry, project-root path resolution
│   ├── urls.py                        # /health/ and /api/ routing
│   ├── asgi.py
│   └── wsgi.py
└── prediction\                        # Dedicated CariesGuard inference application
    ├── __init__.py
    ├── apps.py                        # PredictionConfig
    ├── models.py                      # Clean application models placeholder
    ├── serializers.py                 # PredictionRequestSerializer (validates 8 features & frontend data)
    ├── services.py                    # Singleton model caching, feature extraction, inference execution
    ├── urls.py                        # /api/predict/ and /api/model-status/ endpoints
    ├── views.py                       # PredictionView & ModelStatusView APIViews
    └── tests.py                       # 13 comprehensive unit, validation, and integration tests
```

---

## 2. Dependencies

The backend utilizes the existing Python environment:

| Package | Version | Purpose |
|---|---|---|
| `Django` | 5.2.17 | Web framework & request routing |
| `djangorestframework` | 3.18.0 | Serializers, API views, error formatters |
| `django-cors-headers` | 4.9.0 | CORS middleware for React frontend integration |
| `joblib` | 1.5.3 | Serialized model loading (`best_caries_model.joblib`) |
| `scikit-learn` | 1.7.2 | Fitted `ColumnTransformer` & `LogisticRegression` pipeline |
| `pandas` | 2.3.3 | DataFrame construction for pipeline input |
| `numpy` | 2.2.6 | Array formatting & `np.nan` missing-value handling |

---

## 3. Model Loading & In-Memory Caching

- **Resolved Model Path:**  
  `E:\Projects\CarriesGuard\models\best_caries_model.joblib`  
  Resolved dynamically relative to the project root (`Path(__file__).resolve().parent.parent.parent / 'models' / 'best_caries_model.joblib'`).
- **Singleton In-Memory Cache:**  
  `prediction.services.get_model()` loads the 12MB serialized pipeline once on startup/first call into memory (`_CACHED_MODEL`), guaranteeing $O(1)$ memory access without repeated disk I/O on successive inference requests.
- **Expected Feature Schema (8 Features):**
  1. `RIDAGEYR` (Age in years, continuous 1–120)
  2. `RIAGENDR` (Gender, 1.0=Male, 2.0=Female)
  3. `DMDHHSIZ` (Household size, 1.0–7.0)
  4. `INDFMPIR` (Poverty income ratio, continuous 0.0–5.0, or missing)
  5. `OHQ030` (Time since last dental visit, 1–7, 77, 99)
  6. `OHQ033` (Reason for last visit, 1–5, 7, 9, or missing)
  7. `OHQ770` (Inability to get needed dental care past year, 1=Yes, 2=No, or missing)
  8. `OHQ845` (Self-rated condition of teeth & gums, 1=Excellent to 5=Poor)

---

## 4. API Endpoints & Request/Response Formats

### Primary Endpoint: `POST /api/predict/`

#### Option A: Direct 8 NHANES Feature Payload
```json
{
  "RIDAGEYR": 42.0,
  "RIAGENDR": 2.0,
  "DMDHHSIZ": 3.0,
  "INDFMPIR": 1.8,
  "OHQ030": 2.0,
  "OHQ033": 1.0,
  "OHQ770": 2.0,
  "OHQ845": 3.0
}
```

#### Option B: React Frontend Assessment Form Payload
```json
{
  "fullName": "Jane Doe",
  "age": "32",
  "gender": "female",
  "dentalVisitFrequency": "every_6m",
  "conditions": ["none"],
  "previousExtraction": "no",
  "fluorideHistory": "recent",
  "brushingFrequency": "twice_plus",
  "flossingFrequency": "daily",
  "mouthwashUsage": "daily",
  "sugarIntake": "low",
  "waterSource": "fluoridated_tap",
  "smokingStatus": "never"
}
```

#### Standard API Response Format (`200 OK`)
```json
{
  "predicted_class": 0,
  "prediction_label": "No untreated coronal caries identified",
  "caries_probability": 0.4439,
  "no_caries_probability": 0.5561,
  "risk_score": 44,
  "risk_level": "MODERATE",
  "model_version": "CariesGuard-LR-v1.0 (NHANES 2017-2018)",
  "features_used": {
    "RIDAGEYR": 42.0,
    "RIAGENDR": 2.0,
    "DMDHHSIZ": 3.0,
    "INDFMPIR": 1.8,
    "OHQ030": 2.0,
    "OHQ033": 1.0,
    "OHQ770": 2.0,
    "OHQ845": 3.0
  },
  "disclaimer": {
    "dataset_source": "CDC NHANES 2017–2018 cross-sectional dental examination and questionnaire data.",
    "scope_of_model": "This model identifies statistical patterns associated with existing untreated coronal caries at the time of examination.",
    "nature_of_estimate": "This is a research-based screening estimate, NOT a prediction of future cavity development and NOT a clinical diagnosis.",
    "professional_exam_notice": "This digital screening tool cannot replace an in-person visual, tactile, and radiographic examination by a licensed dental professional.",
    "error_limitations": "Statistical classification models have inherent limitations and may produce false positive or false negative results."
  }
}
```

---

## 5. Structural Skip Handling

According to the official NHANES survey protocol:
- If a participant has never visited a dentist (`OHQ030 == 7`), reason for visit (`OHQ033`) and inability to get dental care (`OHQ770`) are structurally skipped.
- The service layer passes `np.nan` (rendered as `null` in JSON) directly into the model's fitted `SimpleImputer` steps.
- The backend does **not** invent or impute artificial answers before sending data into the pipeline.

---

## 6. CORS Configuration for React Frontend

In `cariesguard_backend/settings.py`:
- `CORS_ALLOW_ALL_ORIGINS = False` (Strict origin control)
- Allowed development origins:
  - `http://localhost:5173` (Vite dev server)
  - `http://127.0.0.1:5173`
  - `http://localhost:3000`
  - `http://127.0.0.1:3000`
- `CORS_ALLOW_CREDENTIALS = True`
- `CORS_ALLOW_METHODS = ['GET', 'POST', 'OPTIONS']`

---

## 7. Testing & Verification

1. **Django System Checks**:
   - Command: `python manage.py check`
   - Output: `System check identified no issues (0 silenced).`

2. **Database Migrations**:
   - Command: `python manage.py migrate`
   - Output: Initial auth/session tables applied successfully.

3. **Automated Unit & Integration Test Suite (`backend/prediction/tests.py`)**:
   - Command: `python manage.py test prediction`
   - Result: **13 tests ran in 8.2s — All 13 PASSED (OK)**.
   - Test breakdown:
     - `test_model_artifact_resolution`: Resolved path verified.
     - `test_model_loading_and_singleton_caching`: Caching verified.
     - `test_model_pipeline_steps`: `preprocessor` + `classifier` verified.
     - `test_health_check`: `GET /health/` verified.
     - `test_model_status_endpoint`: `GET /api/model-status/` verified.
     - `test_valid_prediction_nhanes_schema`: Verified `POST /api/predict/`.
     - `test_valid_prediction_react_frontend_schema`: Verified React payload mapping.
     - `test_structural_missing_values_skip_logic`: Verified `OHQ030 == 7` skip.
     - `test_missing_input_fields_safe_handling`: Graceful handling of omitted optional inputs.
     - `test_invalid_negative_age`: HTTP 400 Bad Request verified.
     - `test_invalid_excessive_age`: HTTP 400 Bad Request verified (>120 yrs).
     - `test_invalid_gender_value`: HTTP 400 Bad Request verified.
     - `test_invalid_ohq030_code`: HTTP 400 Bad Request verified.

---

## 8. Unresolved Issues

- **None**: All objectives, constraints, safety disclaimers, and validation rules are satisfied.
- The original NHANES dataset files (`dataset/`), processed labels (`data/`), model artifact (`models/best_caries_model.joblib`), and React frontend (`src/`) remain completely untouched.

