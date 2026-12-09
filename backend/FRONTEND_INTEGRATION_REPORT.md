# CariesGuard AI — Complete Assessment & ML Frontend Integration Report

**Date:** November 2026  
**Project Workspace:** `E:\Projects\CarriesGuard`  
**Backend:** Django REST Framework at `http://127.0.0.1:8000/api/predict/`  
**Frontend:** React (Vite + Tailwind CSS)  
**Trained Model:** `models/best_caries_model.joblib` (NHANES 2017–2018 Logistic Regression)  
**Status:** Complete, Verified, End-to-End Workflow Fully Functional  

---

## 1. Questionnaire Restructuring

The React questionnaire (`src/pages/AssessmentPage.jsx`) was reorganized to align with the 8 features required by the trained Logistic Regression model:

- **Section A — Personal Information**:
  - `Age`: Numeric input (1–120 years). Mapped to `RIDAGEYR` (top-coded at 80 years per NHANES protocol).
  - `Gender`: Biological sex (`RIAGENDR`: 1 = Male, 2 = Female).
  - `Household Size`: Total household members (`DMDHHSIZ`: 1 to 7+).
- **Section B — Dental Visit History**:
  - `When did you last visit a dentist?`: Time since last dental visit (`OHQ030`: codes 1–7).
  - `What was the main reason for your last visit?`: Primary motivation (`OHQ033`: codes 1–5).
- **Section C — Access to Dental Care**:
  - `During the past 12 months, were you unable to obtain needed dental care?`: Barrier indicator (`OHQ770`: 1 = Yes, 2 = No).
- **Section D — Oral Health**:
  - `How would you rate the condition of your teeth and gums?`: Self-assessment (`OHQ845`: 1 = Excellent to 5 = Poor).
- **Section E — Socioeconomic Demographic Context**:
  - `Family Poverty-Income Ratio (INDFMPIR)`: To respect user financial privacy, users are **not** asked to calculate or disclose poverty ratios. `INDFMPIR` is passed as `null` in the payload, allowing the preprocessing pipeline to apply its fitted median imputation (2.14).

### Questions Removed from Primary Model Screening
Non-model questions (brushing frequency, flossing frequency, mouthwash, sugar intake, water fluoridation, smoking status, prior extractions) were removed from the model feature payload to prevent data fabrication and ensure predictions stem from model weights.

---

## 2. Verified Feature Mappings

Every user response is mapped directly to the original NHANES 2017–2018 coding schema:

| Question | Frontend Field | NHANES Feature | Value Coding |
|---|---|---|---|
| Age in years | `formData.age` | `RIDAGEYR` | Numeric (1–80, top-coded at 80 for 80+) |
| Gender | `formData.gender` | `RIAGENDR` | `1` = Male, `2` = Female |
| Household size | `formData.householdSize` | `DMDHHSIZ` | `1` to `6`, `7` = 7 or more persons |
| Poverty-to-income ratio | *(Omitted)* | `INDFMPIR` | `null` (imputed with training median: 2.14) |
| Last dental visit | `formData.dentalVisitRecency`| `OHQ030` | `1` = ≤6m, `2` = 6m–1yr, `3` = 1–2yr, `4` = 2–3yr, `5` = 3–5yr, `6` = >5yr, `7` = Never |
| Reason for last visit | `formData.visitReason` | `OHQ033` | `1` = Routine/check-up, `2` = Recall, `3` = Pain/hurting, `4` = Treatment, `5` = Other |
| Care barrier past year | `formData.unmetDentalNeed` | `OHQ770` | `1` = Yes, `2` = No |
| Self-rated oral health | `formData.oralHealthRating` | `OHQ845` | `1` = Excellent, `2` = Very Good, `3` = Good, `4` = Fair, `5` = Poor |

---

## 3. Missing-Value & Skip Logic Handling

1. **Structural Skips for Non-Attendees (`OHQ030 == 7`)**:
   - If a participant selects *"Never have been to a dentist"* (`OHQ030 == 7`), the reason for visit question (`OHQ033`) is automatically skipped in the UI, and `null` is submitted.
   - In accordance with NHANES survey design, unencountered events are passed as `null` into the model's fitted `SimpleImputer` rather than inventing an artificial visit reason.
2. **Care Barrier Preservation (`OHQ770`)**:
   - Participants who have never visited a dentist can still report whether they experienced an unmet dental need during the past year. If left unanswered, `null` is passed safely.
3. **Poverty Ratio (`INDFMPIR`) Imputation**:
   - Submitting `INDFMPIR: null` invokes the scikit-learn pipeline's `SimpleImputer(strategy='median')`, which applies the median ($2.14$) established during training.

---

## 4. API Request & Response Examples

### HTTP Request
`POST http://127.0.0.1:8000/api/predict/`  
`Content-Type: application/json`

```json
{
  "RIDAGEYR": 32.0,
  "RIAGENDR": 2.0,
  "DMDHHSIZ": 3.0,
  "INDFMPIR": null,
  "OHQ030": 1.0,
  "OHQ033": 1.0,
  "OHQ770": 2.0,
  "OHQ845": 2.0,
  "fullName": "Jane Doe"
}
```

### HTTP Response (`200 OK`)
```json
{
  "predicted_class": 0,
  "prediction_label": "No untreated coronal caries identified",
  "caries_probability": 0.2939,
  "no_caries_probability": 0.7061,
  "probability_percentage": 29.4,
  "model_version": "CariesGuard-LR-v1.0 (NHANES 2017-2018)",
  "features_used": {
    "RIDAGEYR": 32.0,
    "RIAGENDR": 2.0,
    "DMDHHSIZ": 3.0,
    "INDFMPIR": null,
    "OHQ030": 1.0,
    "OHQ033": 1.0,
    "OHQ770": 2.0,
    "OHQ845": 2.0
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

## 5. Files Modified

1. `src/pages/AssessmentPage.jsx`:
   - Redesigned into 4 clean steps: Personal Information, Dental History & Care Access, Oral Health & Socioeconomic Context, and Review & Screening.
   - Connected `handleSubmit` to `http://127.0.0.1:8000/api/predict/` with loading states and error handling.
   - Added skip logic for `OHQ033` when `OHQ030 == 7`.
2. `src/pages/ResultsPage.jsx`:
   - Removed client-side heuristic score calculation (`evaluateCariesRisk`).
   - Integrated real Django prediction response: displays `prediction_label`, `caries_probability`, decision threshold explanation, and feature input audit table.
   - Added explicit guidance on professional dental examinations and research limitations.
3. `backend/prediction/services.py`:
   - Updated age parsing to top-code ages > 80 years at 80.0, aligning with NHANES protocol.
   - Added `probability_percentage` to payload.

---

## 6. Age Validation Protocol & Range Enforcement

In CDC NHANES, age is top-coded at 80 years old (`RIDAGEYR == 80` represents participants aged 80 and above), and the survey includes participants aged 1 and older.

### Enforced Rules
1. **React Questionnaire (`src/pages/AssessmentPage.jsx`)**:
   - Question text: `"What is your age?"`
   - Explicit subtitle notice: `"For this model, ages 80 and above are represented by 80."`
   - Form inputs: `min="1" max="80" step="1"`.
   - Client-side validation: Rejects ages $< 1$ with an explicit validation alert.
   - Model submission: If a user enters an age $\ge 80$, the frontend submits `RIDAGEYR: 80`. Raw inputs $> 80$ are prevented from being submitted to the model pipeline.
2. **Django Backend Serializer (`backend/prediction/serializers.py`)**:
   - Direct `RIDAGEYR` field: `min_value=1.0`, `max_value=80.0`.
   - Rejects missing age (neither `RIDAGEYR` nor `age` provided) with HTTP 400.
   - Rejects out-of-bounds inputs ($< 1$ or $> 80$) with HTTP 400 Bad Request and descriptive validation messages.
   - Prevents silent clipping of invalid API inputs.

---

## 7. End-to-End Test Results

1. **Vite Frontend Production Build**:
   - `npm run build` completed in 3.09s with zero errors.
2. **Django Backend Unit Tests (`python manage.py test prediction`)**:
   - **20/20 tests passed** in 3.19s:
     - `test_age_1_accepted`: Accepted (200 OK) for both `RIDAGEYR: 1.0` and `age: "1"`.
     - `test_age_24_accepted`: Accepted (200 OK) for both `RIDAGEYR: 24.0` and `age: "24"`.
     - `test_age_80_accepted`: Accepted (200 OK) for both `RIDAGEYR: 80.0` and `age: "80"`.
     - `test_age_0_rejected`: Rejected (400 Bad Request) for both `RIDAGEYR: 0.0` and `age: "0"`.
     - `test_age_81_rejected`: Rejected (400 Bad Request) for both `RIDAGEYR: 81.0` and `age: "81"`.
     - `test_negative_age_rejected`: Rejected (400 Bad Request) for both `RIDAGEYR: -5.0` and `age: "-1"`.
     - `test_missing_age_rejected`: Rejected (400 Bad Request) when age is omitted entirely.
     - `test_model_artifact_resolution`, `test_model_loading_and_singleton_caching`, `test_model_pipeline_steps`: Model pipeline loads intact.
     - `test_health_check`, `test_model_status_endpoint`: API operational.
     - `test_valid_prediction_nhanes_schema`, `test_valid_prediction_react_frontend_schema`: Classification & probabilities computed properly.
     - `test_structural_missing_values_skip_logic`: `OHQ030 == 7` skip logic verified.
     - `test_missing_input_fields_safe_handling`: Imputer fallbacks verified.
     - `test_invalid_excessive_age`, `test_invalid_gender_value`, `test_invalid_ohq030_code`: Input validation verified.
3. **End-to-End API Inference Verification**:
   - **Case 1 (Routine Checkup, Age 32, Female)**: Status 200, Class 0 ("No untreated coronal caries identified"), Probability 29.4%.
   - **Case 2 (Never Visited Dentist, Age 24, Male)**: Status 200, Class 0, Probability 49.7%, OHQ033 and OHQ770 correctly handled as `null` skips.
   - **Case 3 (Symptomatic Pain, Barriers to Care, Age 55, Female)**: Status 200, Class 1 ("Existing untreated coronal caries identified"), Probability 88.0%.
   - **Case 4 (Validation Error Handling, Out of Bounds / Negative Age)**: Status 400 Bad Request with field error detail.

---

## 8. Remaining Limitations

- **Cross-Sectional Benchmark**: The underlying model detects existing active untreated coronal caries at the time of examination; it is not a longitudinal predictor of future tooth decay.
- **Observational Screening**: The tool cannot replace tactile probing, bitewing radiographs, and diagnosis by a licensed dentist.

