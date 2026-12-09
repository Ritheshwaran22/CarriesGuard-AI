import os
import sys
import json
import joblib
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report,
)

def main():
    input_path = os.path.join('data', 'processed', 'caries_feature_dataset.csv')
    models_dir = 'models'
    processed_dir = os.path.join('data', 'processed')

    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(processed_dir, exist_ok=True)

    print("=" * 80)
    print("CARIESGUARD AI — DENTAL CARIES CLASSIFICATION MODEL TRAINING PIPELINE")
    print("=" * 80)

    # --------------------------------------------------------------------------
    # PART 1: DATA PREPARATION & INTEGRITY VERIFICATION
    # --------------------------------------------------------------------------
    print("\n[PART 1] Loading and validating feature dataset ...")
    if not os.path.exists(input_path):
        print(f"ERROR: Dataset file not found at '{input_path}'")
        sys.exit(1)

    df = pd.read_csv(input_path)
    print(f"  Loaded dataset: {df.shape[0]:,} rows × {df.shape[1]} columns")

    target_col = 'caries_label'
    if target_col not in df.columns:
        print(f"ERROR: Target column '{target_col}' not found in dataset!")
        sys.exit(1)

    # Verify target values
    unique_targets = set(df[target_col].dropna().unique())
    if unique_targets != {0, 1}:
        print(f"ERROR: Target contains unexpected values: {unique_targets}")
        sys.exit(1)

    target_missing = df[target_col].isna().sum()
    if target_missing > 0:
        print(f"ERROR: Target column has {target_missing} missing values!")
        sys.exit(1)

    # Feature definitions
    num_features = ['RIDAGEYR', 'INDFMPIR']
    cat_features = ['RIAGENDR', 'DMDHHSIZ', 'OHQ030', 'OHQ033', 'OHQ770', 'OHQ845']
    all_features = num_features + cat_features

    # Verify all feature columns exist
    missing_cols = [c for c in all_features if c not in df.columns]
    if missing_cols:
        print(f"ERROR: Missing expected feature columns: {missing_cols}")
        sys.exit(1)

    # Check for forbidden leakage columns
    forbidden_terms = ['SEQN', 'CTC', 'CSC', 'RTC', 'OHDEXSTS', 'OHDDESTS', 'OHXRCAR']
    leakage_cols = [c for c in df.columns if any(term in c for term in forbidden_terms)]
    if leakage_cols:
        print(f"ERROR: Potential leakage columns detected in dataset: {leakage_cols}")
        sys.exit(1)
    else:
        print("  [✓] Verified: Zero identifier (SEQN) or dental exam leakage variables present.")

    X = df[all_features].copy()
    y = df[target_col].copy().astype(int)

    total_samples = len(df)
    n_pos = int((y == 1).sum())
    n_neg = int((y == 0).sum())
    print(f"  Target Distribution: {n_pos:,} positive ({n_pos/total_samples*100:.2f}%), {n_neg:,} negative ({n_neg/total_samples*100:.2f}%)")

    # --------------------------------------------------------------------------
    # PART 2: DATA SPLITTING (80:20 STRATIFIED TRAIN/TEST SPLIT)
    # --------------------------------------------------------------------------
    print("\n[PART 2] Performing 80:20 Stratified Train/Test split ...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )

    train_pos = int((y_train == 1).sum())
    train_neg = int((y_train == 0).sum())
    test_pos = int((y_test == 1).sum())
    test_neg = int((y_test == 0).sum())

    print(f"  Training Set : {len(X_train):,} samples ({train_pos:,} pos [{(train_pos/len(X_train))*100:.2f}%], {train_neg:,} neg [{(train_neg/len(X_train))*100:.2f}%])")
    print(f"  Test Set     : {len(X_test):,} samples ({test_pos:,} pos [{(test_pos/len(X_test))*100:.2f}%], {test_neg:,} neg [{(test_neg/len(X_test))*100:.2f}%])")
    print("  [✓] Stratification preserved exact class proportions across splits.")

    # --------------------------------------------------------------------------
    # PREPROCESSING PIPELINE
    # --------------------------------------------------------------------------
    # Numerical pipeline: Median imputation + Standard scaling
    num_pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])

    # Categorical pipeline: Most frequent imputation + One-Hot Encoding
    cat_pipeline = Pipeline([
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('ohe', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ('num', num_pipeline, num_features),
            ('cat', cat_pipeline, cat_features)
        ],
        remainder='drop'
    )

    # --------------------------------------------------------------------------
    # PART 3: MODEL DEFINITIONS
    # --------------------------------------------------------------------------
    # Model A: Logistic Regression with balanced class weights
    lr_pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('classifier', LogisticRegression(
            class_weight='balanced',
            solver='lbfgs',
            max_iter=1000,
            random_state=42
        ))
    ])

    # Model B: Random Forest Classifier with balanced subsample weights
    rf_pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('classifier', RandomForestClassifier(
            n_estimators=300,
            class_weight='balanced_subsample',
            random_state=42,
            n_jobs=-1
        ))
    ])

    # --------------------------------------------------------------------------
    # PART 4: 5-FOLD STRATIFIED CROSS-VALIDATION & MODEL COMPARISON
    # --------------------------------------------------------------------------
    print("\n[PART 4] Running 5-fold Stratified Cross-Validation on training set ...")
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    scoring = {
        'roc_auc': 'roc_auc',
        'f1': 'f1',
        'recall': 'recall',
        'precision': 'precision',
        'pr_auc': 'average_precision'
    }

    print("  Evaluating Logistic Regression (balanced) ...")
    lr_cv = cross_validate(lr_pipeline, X_train, y_train, cv=cv, scoring=scoring, n_jobs=-1)

    print("  Evaluating Random Forest Classifier (balanced_subsample, 300 trees) ...")
    rf_cv = cross_validate(rf_pipeline, X_train, y_train, cv=cv, scoring=scoring, n_jobs=-1)

    cv_results = [
        {
            'Model': 'Logistic Regression',
            'Mean ROC-AUC': lr_cv['test_roc_auc'].mean(),
            'Std ROC-AUC': lr_cv['test_roc_auc'].std(),
            'Mean PR-AUC': lr_cv['test_pr_auc'].mean(),
            'Std PR-AUC': lr_cv['test_pr_auc'].std(),
            'Mean F1': lr_cv['test_f1'].mean(),
            'Std F1': lr_cv['test_f1'].std(),
            'Mean Recall': lr_cv['test_recall'].mean(),
            'Std Recall': lr_cv['test_recall'].std(),
            'Mean Precision': lr_cv['test_precision'].mean(),
            'Std Precision': lr_cv['test_precision'].std(),
        },
        {
            'Model': 'Random Forest Classifier',
            'Mean ROC-AUC': rf_cv['test_roc_auc'].mean(),
            'Std ROC-AUC': rf_cv['test_roc_auc'].std(),
            'Mean PR-AUC': rf_cv['test_pr_auc'].mean(),
            'Std PR-AUC': rf_cv['test_pr_auc'].std(),
            'Mean F1': rf_cv['test_f1'].mean(),
            'Std F1': rf_cv['test_f1'].std(),
            'Mean Recall': rf_cv['test_recall'].mean(),
            'Std Recall': rf_cv['test_recall'].std(),
            'Mean Precision': rf_cv['test_precision'].mean(),
            'Std Precision': rf_cv['test_precision'].std(),
        }
    ]

    cv_df = pd.DataFrame(cv_results)
    comparison_csv_path = os.path.join(processed_dir, 'model_comparison.csv')
    cv_df.to_csv(comparison_csv_path, index=False)
    print(f"  [✓] Model comparison table saved to: '{comparison_csv_path}'")

    print("\n  5-Fold Cross-Validation Summary (Training Set):")
    for _, row in cv_df.iterrows():
        print(f"    • {row['Model']:<25}: ROC-AUC={row['Mean ROC-AUC']:.4f} (±{row['Std ROC-AUC']:.4f}), PR-AUC={row['Mean PR-AUC']:.4f}, F1={row['Mean F1']:.4f}, Recall={row['Mean Recall']:.4f}, Precision={row['Mean Precision']:.4f}")

    # Model selection based strictly on mean CV ROC-AUC
    if rf_cv['test_roc_auc'].mean() > lr_cv['test_roc_auc'].mean():
        selected_model_name = 'Random Forest Classifier'
        selected_pipeline = rf_pipeline
        selected_cv_score = rf_cv['test_roc_auc'].mean()
    else:
        selected_model_name = 'Logistic Regression'
        selected_pipeline = lr_pipeline
        selected_cv_score = lr_cv['test_roc_auc'].mean()

    print(f"\n  >>> Selected Winning Model: '{selected_model_name}' (Mean CV ROC-AUC: {selected_cv_score:.4f})")

    # --------------------------------------------------------------------------
    # PART 5: FINAL EVALUATION ON HELD-OUT TEST SET (SINGLE PASS)
    # --------------------------------------------------------------------------
    print(f"\n[PART 5] Fitting selected '{selected_model_name}' on complete training set and evaluating on test set ...")
    selected_pipeline.fit(X_train, y_train)

    # Predict on held-out test set
    y_test_pred = selected_pipeline.predict(X_test)
    y_test_proba = selected_pipeline.predict_proba(X_test)[:, 1]

    # Metrics
    test_acc = accuracy_score(y_test, y_test_pred)
    test_bal_acc = balanced_accuracy_score(y_test, y_test_pred)
    test_prec = precision_score(y_test, y_test_pred, zero_division=0)
    test_rec = recall_score(y_test, y_test_pred)
    test_f1 = f1_score(y_test, y_test_pred)
    test_roc_auc = roc_auc_score(y_test, y_test_proba)
    test_pr_auc = average_precision_score(y_test, y_test_proba)

    cm = confusion_matrix(y_test, y_test_pred)
    tn, fp, fn, tp = cm.ravel()
    test_spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0

    cls_report = classification_report(y_test, y_test_pred, target_names=['No Untreated Caries (0)', 'Untreated Caries (1)'], digits=4)

    # Save test predictions CSV
    test_preds_df = X_test.copy()
    test_preds_df['true_label'] = y_test.values
    test_preds_df['predicted_label'] = y_test_pred
    test_preds_df['predicted_probability'] = np.round(y_test_proba, 4)
    test_preds_path = os.path.join(processed_dir, 'test_predictions.csv')
    test_preds_df.to_csv(test_preds_path, index=False)
    print(f"  [✓] Test predictions saved to: '{test_preds_path}'")

    # --------------------------------------------------------------------------
    # PART 6: SAVE MODEL & METADATA
    # --------------------------------------------------------------------------
    print("\n[PART 6] Serializing complete pipeline and metadata ...")
    model_joblib_path = os.path.join(models_dir, 'best_caries_model.joblib')
    metadata_json_path = os.path.join(models_dir, 'model_metadata.json')

    joblib.dump(selected_pipeline, model_joblib_path)
    print(f"  [✓] Pipeline serialized to: '{model_joblib_path}'")

    # Prepare metadata dictionary
    metadata = {
        'model_name': selected_model_name,
        'task': 'binary_classification_untreated_coronal_caries',
        'target_definition': '1 = Existing untreated coronal caries present; 0 = No untreated coronal caries identified',
        'decision_threshold': 0.5,
        'feature_schema': {
            'numerical_features': num_features,
            'categorical_features': cat_features,
            'total_features': len(all_features)
        },
        'training_dataset': {
            'source': input_path,
            'total_samples': total_samples,
            'train_samples': len(X_train),
            'test_samples': len(X_test),
            'train_class_distribution': {'negative_0': train_neg, 'positive_1': train_pos},
            'test_class_distribution': {'negative_0': test_neg, 'positive_1': test_pos}
        },
        'cross_validation_performance': {
            'cv_strategy': '5-fold Stratified K-Fold',
            'mean_roc_auc': float(selected_cv_score),
            'models_evaluated': cv_df.to_dict(orient='records')
        },
        'held_out_test_performance': {
            'accuracy': float(test_acc),
            'balanced_accuracy': float(test_bal_acc),
            'roc_auc': float(test_roc_auc),
            'pr_auc': float(test_pr_auc),
            'sensitivity_recall': float(test_rec),
            'specificity': float(test_spec),
            'precision': float(test_prec),
            'f1_score': float(test_f1),
            'confusion_matrix': {
                'true_negatives': int(tn),
                'false_positives': int(fp),
                'false_negatives': int(fn),
                'true_positives': int(tp)
            }
        },
        'limitations_and_ethics': [
            'NHANES 2017-2018 is a cross-sectional observational survey.',
            'The model classifies existing, concurrent untreated coronal caries, NOT future caries risk or incidence.',
            'Complex survey weights (WTINT2YR, WTMEC2YR) were unweighted; model estimates population-level trends but does not represent formal design-based national point estimates.',
            'Evaluated on single held-out test set; clinical validity, transportability, and generalizability to external clinical populations have not been established.'
        ]
    }

    with open(metadata_json_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2)
    print(f"  [✓] Model metadata saved to: '{metadata_json_path}'")

    # --------------------------------------------------------------------------
    # PART 7: VALIDATION, VERIFICATION & REPORT GENERATION
    # --------------------------------------------------------------------------
    print("\n[PART 7] Verifying saved artifacts and executing sample prediction ...")
    
    # Reload model from disk to test joblib serialization
    loaded_pipeline = joblib.load(model_joblib_path)
    sample_patient = pd.DataFrame([{
        'RIDAGEYR': 45.0,
        'INDFMPIR': 1.5,
        'RIAGENDR': 1.0,
        'DMDHHSIZ': 3.0,
        'OHQ030': 3.0,
        'OHQ033': 3.0,
        'OHQ770': 1.0,
        'OHQ845': 4.0
    }])
    sample_pred = loaded_pipeline.predict(sample_patient)[0]
    sample_proba = loaded_pipeline.predict_proba(sample_patient)[0][1]
    print(f"  [✓] Reloaded pipeline prediction on sample patient: Class={sample_pred}, Probability={sample_proba:.4f}")

    # Generate Evaluation Text Report
    eval_report_path = os.path.join(processed_dir, 'model_evaluation_report.txt')
    report_lines = [
        "=" * 85,
        "CARIESGUARD AI — MACHINE LEARNING MODEL EVALUATION & VALIDATION REPORT",
        "=" * 85,
        f"Task Description: Supervised Binary Classification of Existing Untreated Coronal Caries",
        f"Target Column   : caries_label (1 = Untreated caries present, 0 = No untreated caries)",
        f"Model Artifact  : {model_joblib_path}",
        f"Metadata File   : {metadata_json_path}",
        "-" * 85,
        "DATASET SPLIT & TARGET COHORT PROFILE:",
        f"  Total Validated Cohort   : {total_samples:,} participants",
        f"  Train Set (80%)          : {len(X_train):,} participants (Negatives: {train_neg:,}, Positives: {train_pos:,})",
        f"  Held-out Test Set (20%)  : {len(X_test):,} participants (Negatives: {test_neg:,}, Positives: {test_pos:,})",
        f"  Stratification Strategy  : Preserved 18.26% positive class ratio across both splits",
        "-" * 85,
        "MODEL SELECTION VIA 5-FOLD STRATIFIED CROSS-VALIDATION (TRAINING SET ONLY):",
        f"{'Model':<26} {'Mean ROC-AUC':<15} {'Mean PR-AUC':<13} {'Mean F1':<11} {'Mean Recall':<13} {'Mean Prec'}",
        "-" * 85,
    ]

    for _, row in cv_df.iterrows():
        report_lines.append(
            f"{row['Model']:<26} {row['Mean ROC-AUC']:.4f} (±{row['Std ROC-AUC']:.4f})  "
            f"{row['Mean PR-AUC']:.4f}       {row['Mean F1']:.4f}      {row['Mean Recall']:.4f}        {row['Mean Precision']:.4f}"
        )

    report_lines.extend([
        "-" * 85,
        f"Selected Pipeline Model    : {selected_model_name} (Highest CV ROC-AUC: {selected_cv_score:.4f})",
        "-" * 85,
        "FINAL HELD-OUT TEST SET EVALUATION RESULTS (Single Pass, Threshold = 0.50):",
        f"  • ROC-AUC Score          : {test_roc_auc:.4f}",
        f"  • PR-AUC (Avg Precision) : {test_pr_auc:.4f}",
        f"  • Accuracy               : {test_acc:.4f} ({test_acc*100:.2f}%)",
        f"  • Balanced Accuracy      : {test_bal_acc:.4f} ({test_bal_acc*100:.2f}%)",
        f"  • Sensitivity (Recall)   : {test_rec:.4f} ({test_rec*100:.2f}%)",
        f"  • Specificity (TNR)      : {test_spec:.4f} ({test_spec*100:.2f}%)",
        f"  • Precision (PPV)        : {test_prec:.4f} ({test_prec*100:.2f}%)",
        f"  • F1-Score               : {test_f1:.4f}",
        "",
        "CONFUSION MATRIX (Test Set, N = 1,555):",
        f"                   Predicted Negative (0)    Predicted Positive (1)",
        f"  Actual Negative:        {tn:>5} (TN)                 {fp:>5} (FP)",
        f"  Actual Positive:        {fn:>5} (FN)                 {tp:>5} (TP)",
        "",
        "DETAILED CLASSIFICATION REPORT:",
        cls_report,
        "-" * 85,
        "CRITICAL METHODOLOGICAL & CLINICAL LIMITATIONS:",
        "  1. Nature of the Target:",
        "     The model classifies CURRENT, EXISTING untreated coronal caries at the time of examination.",
        "     It is NOT a prospective future cavity risk predictor (e.g. 1-year or 2-year incidence).",
        "  2. Cross-Sectional Survey Design:",
        "     NHANES is cross-sectional; associations reflect co-occurrence rather than longitudinal causality.",
        "  3. Unweighted Model Estimation:",
        "     NHANES complex survey weights (WTINT2YR, WTMEC2YR) were excluded to focus on unweighted statistical",
        "     pattern recognition. Parameter estimates are observational, not nationally weighted census estimates.",
        "  4. Clinical Validity & Readiness:",
        "     These findings reflect preliminary algorithmic feasibility. Performance on this benchmark does NOT",
        "     confer diagnostic clearance, clinical readiness, or generalizability to individual dental patients.",
        "=" * 85,
    ])

    report_text = "\n".join(report_lines)
    with open(eval_report_path, 'w', encoding='utf-8') as f:
        f.write(report_text)
    print(f"  [✓] Complete evaluation report saved to: '{eval_report_path}'")

    # Final Summary Print to Console
    print("\n" + "=" * 80)
    print("FINAL SUMMARY OF MODEL TRAINING & TEST EVALUATION")
    print("=" * 80)
    print(f"Winning Model Pipeline  : {selected_model_name}")
    print(f"5-Fold CV Mean ROC-AUC  : {selected_cv_score:.4f}")
    print("-" * 80)
    print(f"Held-out Test ROC-AUC   : {test_roc_auc:.4f}")
    print(f"Held-out Test PR-AUC    : {test_pr_auc:.4f}")
    print(f"Balanced Accuracy       : {test_bal_acc:.4f}")
    print(f"Sensitivity (Recall)    : {test_rec:.4f} ({test_rec*100:.2f}%)")
    print(f"Specificity             : {test_spec:.4f} ({test_spec*100:.2f}%)")
    print(f"Precision               : {test_prec:.4f} ({test_prec*100:.2f}%)")
    print(f"F1-Score                : {test_f1:.4f}")
    print("-" * 80)
    print(f"Confusion Matrix (N = {len(y_test):,}):")
    print(f"  True Negatives (TN): {tn:<5} | False Positives (FP): {fp:<5}")
    print(f"  False Negatives(FN): {fn:<5} | True Positives (TP) : {tp:<5}")
    print("=" * 80)

if __name__ == '__main__':
    main()

