import os
import sys
import tempfile
os.environ['MPLCONFIGDIR'] = tempfile.gettempdir()

import joblib
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.inspection import permutation_importance

def main():
    model_path = os.path.join('models', 'best_caries_model.joblib')
    dataset_path = os.path.join('data', 'processed', 'caries_feature_dataset.csv')
    test_preds_path = os.path.join('data', 'processed', 'test_predictions.csv')
    processed_dir = os.path.join('data', 'processed')

    report_path = os.path.join(processed_dir, 'feature_importance_report.txt')
    perm_csv_path = os.path.join(processed_dir, 'feature_importance.csv')
    fig_path = os.path.join(processed_dir, 'feature_importance.png')
    coef_csv_path = os.path.join(processed_dir, 'model_coefficients.csv')

    print("=" * 80)
    print("CARIESGUARD AI — MODEL INTERPRETABILITY & FEATURE IMPORTANCE ANALYSIS")
    print("=" * 80)

    # 1. Load Model and Datasets
    print("\n[1] Loading saved model and datasets ...")
    if not os.path.exists(model_path):
        print(f"ERROR: Model file not found at '{model_path}'")
        sys.exit(1)
    if not os.path.exists(dataset_path):
        print(f"ERROR: Dataset not found at '{dataset_path}'")
        sys.exit(1)
    if not os.path.exists(test_preds_path):
        print(f"ERROR: Test predictions not found at '{test_preds_path}'")
        sys.exit(1)

    model = joblib.load(model_path)
    df = pd.read_csv(dataset_path)
    test_preds_df = pd.read_csv(test_preds_path)

    features = ['RIDAGEYR', 'RIAGENDR', 'DMDHHSIZ', 'INDFMPIR', 'OHQ030', 'OHQ033', 'OHQ770', 'OHQ845']
    target_col = 'caries_label'

    X = df[features]
    y = df[target_col]

    # 2. Reconstruct Same Stratified 80:20 Split & Verify
    print("\n[2] Reconstructing 80:20 Stratified train/test split (random_state=42) ...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=42
    )

    # Verification against saved test predictions
    target_match = (y_test.values == test_preds_df['true_label'].values).all()
    feature_match = True
    for col in features:
        if not (X_test[col].fillna(-999).values == test_preds_df[col].fillna(-999).values).all():
            feature_match = False
            break

    if not (target_match and feature_match):
        print("ERROR: Reconstructed test split does NOT match saved test_predictions.csv!")
        sys.exit(1)
    else:
        print("  [✓] Verified: Reconstructed test split exactly matches saved test predictions (1,555 records).")

    # 3. Calculate Permutation Feature Importance on Held-Out Test Set
    print("\n[3] Calculating Permutation Feature Importance (ROC-AUC, 30 repeats) ...")
    n_repeats = 30
    perm_result = permutation_importance(
        model, X_test, y_test,
        scoring='roc_auc',
        n_repeats=n_repeats,
        random_state=42,
        n_jobs=-1
    )

    perm_df = pd.DataFrame({
        'Feature': features,
        'Mean Importance (ROC-AUC Drop)': perm_result.importances_mean,
        'Std Importance': perm_result.importances_std
    }).sort_values(by='Mean Importance (ROC-AUC Drop)', ascending=False).reset_index(drop=True)

    perm_df.to_csv(perm_csv_path, index=False)
    print(f"  [✓] Saved permutation importance to: '{perm_csv_path}'")

    # 4. Extract Logistic Regression Coefficients & Feature Mapping
    print("\n[4] Extracting fitted preprocessing pipeline coefficients ...")
    preprocessor = model.named_steps['preprocessor']
    classifier = model.named_steps['classifier']

    feature_names_out = preprocessor.get_feature_names_out()
    coefficients = classifier.coef_[0]
    intercept = classifier.intercept_[0]

    coef_records = []
    for name, coef in zip(feature_names_out, coefficients):
        # Extract underlying parent feature
        if name.startswith('num__'):
            orig_feature = name.replace('num__', '')
            level = 'continuous'
        elif name.startswith('cat__'):
            parts = name.replace('cat__', '').split('_')
            orig_feature = parts[0]
            level = '_'.join(parts[1:])
        else:
            orig_feature = name
            level = 'unknown'

        odds_ratio = np.exp(coef)
        coef_records.append({
            'Transformed_Feature': name,
            'Original_Feature': orig_feature,
            'Category_Level': level,
            'Coefficient': coef,
            'Odds_Ratio': odds_ratio,
            'Direction': 'Positive (Increases Odds)' if coef > 0 else 'Negative (Decreases Odds)',
            'Abs_Coefficient': abs(coef)
        })

    coef_df = pd.DataFrame(coef_records).sort_values(by='Abs_Coefficient', ascending=False).reset_index(drop=True)
    coef_df.to_csv(coef_csv_path, index=False)
    print(f"  [✓] Saved mapped model coefficients to: '{coef_csv_path}'")
    print(f"      Model Intercept: {intercept:.4f} (Base Odds: {np.exp(intercept):.4f})")

    # 5. Generate Professional Visualisation (Matplotlib)
    print("\n[5] Generating feature importance visualization plot ...")
    plt.figure(figsize=(12, 8))
    
    # Sort for horizontal bar chart (highest at top)
    plot_df = perm_df.sort_values(by='Mean Importance (ROC-AUC Drop)', ascending=True)
    
    feature_labels = {
        'OHQ845': 'OHQ845 (Self-Rated Teeth/Gums Health)',
        'OHQ030': 'OHQ030 (Time Since Last Dental Visit)',
        'INDFMPIR': 'INDFMPIR (Family Poverty-Income Ratio)',
        'OHQ033': 'OHQ033 (Main Reason for Last Dental Visit)',
        'OHQ770': 'OHQ770 (Needed Care but Could Not Get It)',
        'DMDHHSIZ': 'DMDHHSIZ (Household Size / Crowding)',
        'RIAGENDR': 'RIAGENDR (Gender: Male vs Female)',
        'RIDAGEYR': 'RIDAGEYR (Age in Years at Screening)'
    }
    y_labels = [feature_labels.get(f, f) for f in plot_df['Feature']]
    
    colors = ['#0284c7' if x > 0.01 else '#64748b' for x in plot_df['Mean Importance (ROC-AUC Drop)']]
    
    bars = plt.barh(
        y_labels,
        plot_df['Mean Importance (ROC-AUC Drop)'],
        xerr=plot_df['Std Importance'],
        color=colors,
        alpha=0.88,
        edgecolor='#0f172a',
        capsize=4
    )
    
    plt.axvline(0, color='#334155', linestyle='--', linewidth=0.8)
    plt.xlabel('Mean Drop in Test ROC-AUC (Permutation Importance across 30 Repeats)', fontsize=12, fontweight='bold', labelpad=10)
    plt.title('CariesGuard AI: Permutation Feature Importance on Held-Out Test Set (ROC-AUC)', fontsize=14, fontweight='bold', pad=15)
    plt.grid(axis='x', linestyle=':', alpha=0.6)
    
    # Add numerical value annotations
    for bar, val, std in zip(bars, plot_df['Mean Importance (ROC-AUC Drop)'], plot_df['Std Importance']):
        plt.text(
            bar.get_width() + std + 0.002,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.4f} (±{std:.4f})",
            va='center',
            ha='left',
            fontsize=10,
            color='#0f172a',
            fontweight='semibold'
        )

    plt.xlim(0, max(plot_df['Mean Importance (ROC-AUC Drop)'] + plot_df['Std Importance']) * 1.18)
    plt.tight_layout()
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"  [✓] Feature importance figure saved to: '{fig_path}'")

    # 6. Detailed Analytical Report Generation
    print("\n[6] Compiling comprehensive analytical report ...")

    feature_descriptions = {
        'OHQ845': 'Self-rated oral health (1=Excellent, 2=Very Good, 3=Good, 4=Fair, 5=Poor)',
        'OHQ030': 'Recency of last dental visit (1=<=6m, 2=6-12m, 3=1-2y, 4=2-3y, 5=3-5y, 6=>5y, 7=Never)',
        'INDFMPIR': 'Continuous family income-to-poverty ratio (0 to 5.0, where 5.0=5+ times poverty)',
        'OHQ033': 'Reason for last dental visit (1=Routine exam/cleaning, 2=Called in, 3=Something hurting/wrong, 4=Prior condition, 5=Other)',
        'OHQ770': 'Inability to obtain needed dental care in past 12 months (1=Yes, 2=No)',
        'DMDHHSIZ': 'Total count of individuals in household (1 to 7+)',
        'RIAGENDR': 'Participant biological sex (1=Male, 2=Female)',
        'RIDAGEYR': 'Continuous age in years at screening (1 to 80+)'
    }

    report_lines = [
        "=" * 85,
        "CARIESGUARD AI — MODEL INTERPRETABILITY & FEATURE IMPORTANCE REPORT",
        "=" * 85,
        f"Analyzed Model Artifact : {model_path}",
        f"Evaluation Dataset      : Held-out Test Set (N = {len(X_test):,})",
        f"Importance Scoring      : ROC-AUC Permutation Importance (30 repeats, random_state=42)",
        "-" * 85,
        "SECTION 1: PERMUTATION FEATURE IMPORTANCE RANKING (GLOBAL IMPACT ON ROC-AUC)",
        "-" * 85,
        f"{'Rank':<5} {'Feature':<10} {'Mean ROC-AUC Drop':<20} {'Std Dev':<12} {'Description'}",
        "-" * 85,
    ]

    for rank, row in perm_df.iterrows():
        feat = row['Feature']
        m_drop = row['Mean Importance (ROC-AUC Drop)']
        s_drop = row['Std Importance']
        desc = feature_descriptions.get(feat, '')
        report_lines.append(f"{rank+1:<5} {feat:<10} {m_drop:>10.4f}          {s_drop:>8.4f}     {desc}")

    report_lines.extend([
        "-" * 85,
        "SECTION 2: LOGISTIC REGRESSION COEFFICIENTS & DIRECTIONAL EFFECTS (ODDS RATIOS)",
        "-" * 85,
        f"Model Intercept: {intercept:.4f} (Baseline Odds: {np.exp(intercept):.4f})",
        "",
        f"{'Feature / Level':<24} {'Coefficient (Beta)':<20} {'Odds Ratio':<14} {'Direction'}",
        "-" * 85,
    ])

    for _, row in coef_df.iterrows():
        t_feat = row['Transformed_Feature']
        c_val = row['Coefficient']
        or_val = row['Odds_Ratio']
        d_val = row['Direction']
        report_lines.append(f"{t_feat:<24} {c_val:>12.4f}             {or_val:>8.4f}      {d_val}")

    coef_dict = {r['Transformed_Feature']: (r['Coefficient'], r['Odds_Ratio']) for _, r in coef_df.iterrows()}

    c_845_5, or_845_5 = coef_dict.get('cat__OHQ845_5.0', (0.0, 1.0))
    c_845_4, or_845_4 = coef_dict.get('cat__OHQ845_4.0', (0.0, 1.0))
    c_845_1, or_845_1 = coef_dict.get('cat__OHQ845_1.0', (0.0, 1.0))
    c_030_6, or_030_6 = coef_dict.get('cat__OHQ030_6.0', (0.0, 1.0))
    c_030_1, or_030_1 = coef_dict.get('cat__OHQ030_1.0', (0.0, 1.0))
    c_033_3, or_033_3 = coef_dict.get('cat__OHQ033_3.0', (0.0, 1.0))
    c_033_1, or_033_1 = coef_dict.get('cat__OHQ033_1.0', (0.0, 1.0))
    c_pir, or_pir = coef_dict.get('num__INDFMPIR', (0.0, 1.0))
    c_770_1, or_770_1 = coef_dict.get('cat__OHQ770_1.0', (0.0, 1.0))

    report_lines.extend([
        "-" * 85,
        "SECTION 3: CLINICAL & BEHAVIORAL INTERPRETATION OF TOP CATEGORICAL LEVELS",
        "-" * 85,
        "  1. Self-Rated Oral Health (OHQ845):",
        f"     • OHQ845_5.0 (Self-rated 'Poor'): Beta = {c_845_5:+.4f} (Odds Ratio = {or_845_5:.4f})",
        f"       Participants describing teeth/gums as 'poor' have {or_845_5:.2f} times higher odds",
        "       of presenting with untreated coronal caries compared to the baseline group.",
        f"     • OHQ845_4.0 (Self-rated 'Fair'): Beta = {c_845_4:+.4f} (Odds Ratio = {or_845_4:.4f})",
        f"       Participants describing oral health as 'fair' show {or_845_4:.2f} times elevated odds.",
        f"     • OHQ845_1.0 (Self-rated 'Excellent'): Beta = {c_845_1:+.4f} (Odds Ratio = {or_845_1:.4f})",
        "       Self-rating oral health as 'excellent' strongly associates with lower odds of active decay.",
        "",
        "  2. Dental Visit Timing & Utilization (OHQ030):",
        f"     • OHQ030_6.0 (Last visit > 5 years ago): Beta = {c_030_6:+.4f} (Odds Ratio = {or_030_6:.4f})",
        f"       Extended intervals (>5 yrs) since last visit associate with {or_030_6:.2f} times higher odds of untreated decay.",
        f"     • OHQ030_1.0 (Last visit <= 6 months): Beta = {c_030_1:+.4f} (Odds Ratio = {or_030_1:.4f})",
        f"       Recent routine dental visits associate with {or_030_1:.2f} lower odds of untreated decay.",
        "",
        "  3. Reason for Dental Visit (OHQ033):",
        f"     • OHQ033_3.0 (Went because 'something was wrong/hurting'): Beta = {c_033_3:+.4f} (Odds Ratio = {or_033_3:.4f})",
        f"       Symptom-driven dental visits associate with {or_033_3:.2f} times higher odds of active cavities.",
        f"     • OHQ033_1.0 (Went for routine checkup/cleaning): Beta = {c_033_1:+.4f} (Odds Ratio = {or_033_1:.4f})",
        "",
        "  4. Socioeconomic Poverty-Income Ratio (INDFMPIR):",
        f"     • Continuous standardized INDFMPIR: Beta = {c_pir:+.4f} (Odds Ratio = {or_pir:.4f} per SD)",
        "       Higher family income relative to the federal poverty line associates with lower odds of untreated caries.",
        "",
        "  5. Inability to Access Needed Dental Care (OHQ770):",
        f"     • OHQ770_1.0 (Needed dental care in past year but could not get it): Beta = {c_770_1:+.4f} (Odds Ratio = {or_770_1:.4f})",
        f"       Unmet dental care needs associate with {or_770_1:.2f} times higher odds of untreated cavities.",
        "-" * 85,
        "SECTION 4: METHODOLOGICAL DISTINCTION: PERMUTATION IMPORTANCE VS COEFFICIENTS",
        "-" * 85,
        "  • Permutation Feature Importance:",
        "    - Model-agnostic, test-set performance metric.",
        "    - Evaluates the total global loss of discrimination (ROC-AUC drop) when a feature is shuffled.",
        "    - Captures the holistic value of the entire variable (including all its one-hot dummy levels).",
        "    - Highly sensitive to feature uniqueness: if two features are collinear, permuting either one",
        "      may show reduced importance because the other feature preserves the shared signal.",
        "",
        "  • Logistic Regression Coefficients:",
        "    - Parametric, internal weights representing marginal log-odds adjustments.",
        "    - Reflects the direction (positive vs negative) and magnitude of each individual dummy level or",
        "      continuous unit, holding all other features in the pipeline strictly constant.",
        "    - A feature can have a large coefficient on a rare dummy level (e.g., OHQ845_5.0) while having",
        "      a moderate overall permutation importance if that level is uncommon in the test population.",
        "-" * 85,
        "SECTION 5: CRITICAL SCIENTIFIC & ETHICAL LIMITATIONS",
        "-" * 85,
        "  1. Non-Causality (Correlation != Causation):",
        "     The identified associations represent statistical correlations in observational survey data.",
        "     Reporting a toothache or rating teeth as 'poor' does NOT cause dental caries.",
        "     Dental caries is biologically caused by acidogenic bacterial biofilm metabolizing dietary carbohydrates.",
        "     Questionnaire indicators are concurrent symptoms or behavioral markers of existing disease.",
        "",
        "  2. Cross-Sectional Nature of NHANES:",
        "     NHANES assessments are cross-sectional; cause and effect cannot be temporally disentangled.",
        "     The model classifies CURRENT UNTREATED CARIES, not future caries incidence.",
        "",
        "  3. Unweighted Survey Modeling:",
        "     Survey weights (WTINT2YR, WTMEC2YR) were intentionally unweighted to prioritize statistical pattern",
        "     learning rather than design-based national prevalence estimation.",
        "",
        "  4. Missing Data & Structural Questionnaire Skips:",
        "     Structural skips (such as never-visitors legitimately skipping OHQ033) and missing poverty ratios",
        "     were handled via median and most-frequent imputation within the training pipeline. Future iterations",
        "     may benefit from dedicated missingness indicator columns.",
        "=" * 85,
    ])

    report_text = "\n".join(report_lines)
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_text)
    print(f"  [✓] Complete feature importance report saved to: '{report_path}'")

    # 7. Print Top 5 Most Important Features to Terminal
    print("\n" + "=" * 80)
    print("TOP 5 MOST IMPORTANT PREDICTOR FEATURES (BY TEST ROC-AUC PERMUTATION DROP)")
    print("=" * 80)
    for idx, row in perm_df.head(5).iterrows():
        feat = row['Feature']
        mean_imp = row['Mean Importance (ROC-AUC Drop)']
        std_imp = row['Std Importance']
        desc = feature_descriptions.get(feat, '')
        print(f"  {idx+1}. {feat:<10} : Mean ROC-AUC Drop = {mean_imp:.4f} (±{std_imp:.4f})")
        print(f"     Description: {desc}")
    print("=" * 80)

if __name__ == '__main__':
    main()
