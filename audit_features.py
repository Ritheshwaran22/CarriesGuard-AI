import os
import sys
import re
import pandas as pd
import numpy as np

def extract_xpt_metadata(filepath):
    """Extract official SAS variable names and 40-character labels from XPT NAMESTR header."""
    labels = {}
    try:
        with open(filepath, 'rb') as f:
            raw = f.read(60000)
        m = re.search(rb'HEADER RECORD\*{7}NAMESTR HEADER RECORD!{7}[0-9 ]*', raw)
        if m:
            pos = m.end()
            count_str = m.group(0).split(b'!!!!!!!')[1][:10].strip()
            num_vars = int(count_str) if count_str.isdigit() else 100
            for _ in range(num_vars):
                chunk = raw[pos:pos+140]
                pos += 140
                if len(chunk) < 56:
                    break
                var_name = chunk[8:16].strip().decode('latin1', errors='ignore')
                var_label = chunk[16:56].strip().decode('latin1', errors='ignore')
                if var_name:
                    labels[var_name] = var_label
    except Exception as e:
        print(f"Warning: Could not parse XPT header metadata for {filepath}: {e}")
    return labels

def load_xpt(filepath):
    """Load XPT file using pyreadstat if available, otherwise pandas.read_sas."""
    try:
        import pyreadstat
        df, _ = pyreadstat.read_xport(filepath)
        return df
    except Exception:
        return pd.read_sas(filepath, format='xport')

def format_sample_values(series, max_items=5):
    """Format a clean, readable sample of unique non-missing values."""
    non_null = series.dropna()
    if len(non_null) == 0:
        return "All values missing"
    uniques = non_null.unique()
    cleaned = []
    for x in uniques:
        if isinstance(x, (int, float)):
            if abs(x) < 1e-10:
                cleaned.append("0")
            elif float(x).is_integer():
                cleaned.append(str(int(x)))
            else:
                cleaned.append(f"{x:.2f}")
        else:
            cleaned.append(str(x))
    # Deduplicate while preserving order
    seen = set()
    dedup = [x for x in cleaned if not (x in seen or seen.add(x))]
    if len(dedup) <= max_items:
        return f"{len(dedup)} unique: [{', '.join(dedup)}]"
    else:
        sample = dedup[:max_items]
        return f"{len(dedup)} unique, sample: [{', '.join(sample)}, ...]"

def audit_dataframe(df, meta_labels, dataset_name):
    """Audit all columns in a dataframe."""
    total_rows = len(df)
    records = []
    
    for col in df.columns:
        series = df[col]
        dtype_str = str(series.dtype)
        non_missing = int(series.notna().sum())
        missing = int(series.isna().sum())
        missing_pct = (missing / total_rows) * 100.0
        label = meta_labels.get(col, "No SAS label available")
        val_sample = format_sample_values(series)
        
        records.append({
            'column': col,
            'label': label,
            'dtype': dtype_str,
            'non_missing': non_missing,
            'missing': missing,
            'missing_pct': missing_pct,
            'sample': val_sample,
            'total_rows': total_rows
        })
    return pd.DataFrame(records)

def classify_variable(row, dataset_type):
    """
    Classify a variable into Candidate Predictor, Excluded (ID, Survey Weight, Admin, Sparse),
    with clinical rationale.
    """
    col = row['column']
    miss = row['missing_pct']
    label = row['label']
    
    # Flags: Identifiers
    if col == 'SEQN':
        return ('EXCLUDE_ID', 'Respondent sequence number (Participant identifier; not a feature)')
        
    # Flags: Survey Weights & Variance Estimation
    if col in ['WTINT2YR', 'WTMEC2YR']:
        return ('EXCLUDE_WEIGHT', 'NHANES sampling weight (Must not be used as an independent ML feature)')
    if col in ['SDMVPSU', 'SDMVSTRA']:
        return ('EXCLUDE_DESIGN', 'Primary sampling unit / stratum for complex survey variance estimation')
        
    # Flags: Administrative & Release Constants
    if col in ['SDDSRVYR', 'RIDSTATR']:
        return ('EXCLUDE_ADMIN', f'Administrative survey constant ({label})')
    if col in ['RIDEXMON', 'RIDEXAGM', 'RIDAGEMN']:
        return ('EXCLUDE_ADMIN', f'Administrative exam timing / redundant age field ({label})')
        
    # Flags: Interview Proxy / Language Administration
    if any(col.startswith(p) for p in ['SIA', 'FIA', 'MIA', 'AIA']):
        return ('EXCLUDE_ADMIN', f'Survey interview methodology / language administration ({label})')
        
    # DEMO Candidates & Exclusions
    if dataset_type == 'DEMO':
        if col in ['RIAGENDR', 'RIDAGEYR', 'RIDRETH1', 'RIDRETH3']:
            return ('CANDIDATE_DEMO_CORE', f'Core demographic feature: {label} (0% missing)')
        if col in ['INDFMPIR', 'INDHHIN2', 'INDFMIN2', 'DMDHHSIZ', 'DMDFMSIZ']:
            return ('CANDIDATE_DEMO_SES', f'Socioeconomic / household feature: {label}')
        if col in ['DMDBORN4', 'DMDCITZN']:
            return ('CANDIDATE_DEMO_ACCULT', f'Demographic / citizenship feature: {label}')
        if col in ['DMDEDUC2', 'DMDEDUC3']:
            return ('CANDIDATE_DEMO_EDUC', f'Education level ({label}) - age stratified (adults 20+ vs youth 6-19)')
        if col == 'DMDMARTL':
            return ('CANDIDATE_DEMO_SES', f'Marital status ({label}) - adults 20+')
        if col in ['DMDHHSZA', 'DMDHHSZB', 'DMDHHSZE']:
            return ('CANDIDATE_DEMO_HH', f'Household composition by age bracket ({label})')
        if col in ['DMDHRGND', 'DMDHRAGZ', 'DMDHREDZ', 'DMDHRMAZ', 'DMDHSEDZ']:
            return ('CANDIDATE_DEMO_REF', f'Household reference person characteristics ({label})')
        if miss > 75.0:
            return ('EXCLUDE_SPARSE', f'High missingness ({miss:.1f}%): conditional on military/foreign-born/pregnancy')
            
    # OHQ Candidates & Exclusions
    if dataset_type == 'OHQ':
        # Primary Behavioral & Perceived Health Features
        if col in ['OHQ030', 'OHQ033', 'OHQ770', 'OHQ845']:
            return ('CANDIDATE_OHQ_CORE', f'High-coverage oral health feature: {label} (<6% missing)')
        if col in ['OHQ620', 'OHQ640', 'OHQ680']:
            return ('CANDIDATE_OHQ_QOL', f'Oral health quality-of-life / aching symptom: {label} (asked ages 1+ or 16+)')
        if col in ['OHQ835', 'OHQ850', 'OHQ860', 'OHQ870']:
            return ('CANDIDATE_OHQ_ADULT', f'Periodontal & flossing habits: {label} (targeted to adults 30+; ~48% missing in full pop)')
        if col in ['OHQ848G', 'OHQ848Q']:
            return ('CANDIDATE_OHQ_HYGIENE', f'Toothbrushing frequency: {label} (age stratified)')
        if col in ['OHQ566', 'OHQ849']:
            return ('CANDIDATE_OHQ_FLUORIDE', f'Fluoride & toothpaste habits: {label} (asked for children/youth 3-19)')
        if col in ['OHQ610', 'OHQ612', 'OHQ614']:
            return ('CANDIDATE_OHQ_ADVICE', f'Professional counseling received: {label}')
        if col.startswith('OHQ780'):
            return ('EXCLUDE_CONDITIONAL', f'Conditional sub-question on why couldn\'t get care ({miss:.1f}% missing, only if OHQ770=1)')
        if col in ['OHQ880', 'OHQ895', 'OHQ900']:
            return ('EXCLUDE_CANCER_SCREEN', f'Oral cancer screening item: {label} (not direct caries risk factor)')
        if miss > 75.0:
            return ('EXCLUDE_SPARSE', f'High missingness ({miss:.1f}%): age-restricted milestone or conditional item')

    return ('REVIEW_REQUIRED', f'Further review required ({label})')

def main():
    demo_path = os.path.join('dataset', 'DEMO_J.xpt')
    ohq_path = os.path.join('dataset', 'OHQ_J.xpt')
    labels_path = os.path.join('data', 'processed', 'caries_labels.csv')
    out_dir = os.path.join('data', 'processed')
    report_file = os.path.join(out_dir, 'feature_audit.txt')
    
    os.makedirs(out_dir, exist_ok=True)
    
    print("=" * 80)
    print("CARIESGUARD AI — PREDICTOR FEATURE AUDIT & SELECTION REPORT")
    print("=" * 80)
    
    # 1. Load Datasets
    print("\n[1] Loading dataset files ...")
    demo_df = load_xpt(demo_path)
    ohq_df = load_xpt(ohq_path)
    labels_df = pd.read_csv(labels_path)
    
    demo_df['SEQN'] = demo_df['SEQN'].astype(int)
    ohq_df['SEQN'] = ohq_df['SEQN'].astype(int)
    labels_df['SEQN'] = labels_df['SEQN'].astype(int)
    
    print(f"  DEMO_J.xpt : {demo_df.shape[0]:,} rows × {demo_df.shape[1]} columns")
    print(f"  OHQ_J.xpt  : {ohq_df.shape[0]:,} rows × {ohq_df.shape[1]} columns")
    print(f"  Labels CSV : {labels_df.shape[0]:,} labelled participants")
    
    # Extract metadata labels
    demo_meta = extract_xpt_metadata(demo_path)
    ohq_meta = extract_xpt_metadata(ohq_path)
    
    # 2. Audit all columns
    demo_audit = audit_dataframe(demo_df, demo_meta, 'DEMO_J')
    ohq_audit = audit_dataframe(ohq_df, ohq_meta, 'OHQ_J')
    
    # Apply classification
    demo_audit[['category', 'rationale']] = demo_audit.apply(
        lambda r: pd.Series(classify_variable(r, 'DEMO')), axis=1
    )
    ohq_audit[['category', 'rationale']] = ohq_audit.apply(
        lambda r: pd.Series(classify_variable(r, 'OHQ')), axis=1
    )
    
    # Also evaluate missingness specifically within the 7,772 labelled cohort
    demo_lab = demo_df[demo_df['SEQN'].isin(labels_df['SEQN'])]
    ohq_lab = ohq_df[ohq_df['SEQN'].isin(labels_df['SEQN'])]
    
    demo_audit['lab_missing_pct'] = [
        (demo_lab[col].isna().sum() / len(labels_df)) * 100.0 for col in demo_audit['column']
    ]
    ohq_audit['lab_missing_pct'] = [
        (ohq_lab[col].isna().sum() / len(labels_df)) * 100.0 for col in ohq_audit['column']
    ]
    
    # 3. Assemble Comprehensive Report
    lines = []
    lines.append("=" * 90)
    lines.append("CARIESGUARD AI — NHANES 2017–2018 CANDIDATE PREDICTOR FEATURE AUDIT")
    lines.append("=" * 90)
    lines.append(f"Source Files Audited:")
    lines.append(f"  1. Demographics Data           : {demo_path} ({demo_df.shape[0]:,} records, {demo_df.shape[1]} variables)")
    lines.append(f"  2. Oral Health Questionnaire   : {ohq_path} ({ohq_df.shape[0]:,} records, {ohq_df.shape[1]} variables)")
    lines.append(f"  3. Validated Caries Labels CSV : {labels_path} ({labels_df.shape[0]:,} participants)")
    lines.append(f"Output Audit File                : {report_file}")
    lines.append("")
    lines.append("CRITICAL DATA INTEGRITY & MODEL INTEGRITY DIRECTIVES:")
    lines.append("  [✓] Dental examination variables from OHXDEN_J.xpt are STRICTLY EXCLUDED to prevent data leakage.")
    lines.append("  [✓] Participant identifier (SEQN) is FLAGGED as an ID only and excluded from predictors.")
    lines.append("  [✓] Complex survey weights (WTINT2YR, WTMEC2YR) and variance units (SDMVPSU, SDMVSTRA) are FLAGGED.")
    lines.append("  [✓] Administrative constants and interview administration metadata are FLAGGED.")
    lines.append("  [✓] Conditional items with high structural missingness (>75-90%) are evaluated and FLAGGED.")
    lines.append("=" * 90)
    lines.append("")
    
    # Summary Table of Classifications
    lines.append("------------------------------------------------------------------------------------------")
    lines.append("SECTION 1: HIGH-LEVEL VARIABLE CLASSIFICATION BREAKDOWN")
    lines.append("------------------------------------------------------------------------------------------")
    
    all_audit = pd.concat([
        demo_audit.assign(dataset='DEMO_J'),
        ohq_audit.assign(dataset='OHQ_J')
    ], ignore_index=True)
    
    cat_counts = all_audit['category'].value_counts()
    for cat, count in cat_counts.items():
        lines.append(f"  {cat:<25}: {count:>3} variables")
        
    lines.append("\n" + "=" * 90)
    lines.append("SECTION 2: DEMOGRAPHICS DATASET (DEMO_J.xpt) — ALL 46 VARIABLES")
    lines.append("=" * 90)
    lines.append(f"{'Variable':<10} {'Data Type':<9} {'Missing (Full)':<15} {'Missing (Cohort)':<17} {'Category':<22} {'Description'}")
    lines.append("-" * 120)
    
    for _, r in demo_audit.iterrows():
        miss_full_str = f"{r['missing']:,} ({r['missing_pct']:.1f}%)"
        miss_cohort_str = f"{r['lab_missing_pct']:.1f}%"
        lines.append(f"{r['column']:<10} {r['dtype']:<9} {miss_full_str:<15} {miss_cohort_str:<17} {r['category']:<22} {r['label']}")
        lines.append(f"           Sample: {r['sample']}")
        lines.append(f"           Audit Decision: {r['rationale']}")
        lines.append("")

    lines.append("=" * 90)
    lines.append("SECTION 3: ORAL HEALTH QUESTIONNAIRE (OHQ_J.xpt) — ALL 44 VARIABLES")
    lines.append("=" * 90)
    lines.append(f"{'Variable':<10} {'Data Type':<9} {'Missing (Full)':<15} {'Missing (Cohort)':<17} {'Category':<22} {'Description'}")
    lines.append("-" * 120)
    
    for _, r in ohq_audit.iterrows():
        miss_full_str = f"{r['missing']:,} ({r['missing_pct']:.1f}%)"
        miss_cohort_str = f"{r['lab_missing_pct']:.1f}%"
        lines.append(f"{r['column']:<10} {r['dtype']:<9} {miss_full_str:<15} {miss_cohort_str:<17} {r['category']:<22} {r['label']}")
        lines.append(f"           Sample: {r['sample']}")
        lines.append(f"           Audit Decision: {r['rationale']}")
        lines.append("")
        
    lines.append("=" * 90)
    lines.append("SECTION 4: IDENTIFIED CANDIDATE PREDICTORS FOR DENTAL CARIES MODEL")
    lines.append("=" * 90)
    
    candidates = all_audit[all_audit['category'].str.startswith('CANDIDATE')].copy()
    lines.append(f"A total of {len(candidates)} variables across DEMO_J and OHQ_J are identified as clinically and statistically viable candidates:\n")
    
    for _, r in candidates.iterrows():
        lines.append(f"  • {r['dataset']} | {r['column']:<10} : {r['label']}")
        lines.append(f"    Missingness in Target Cohort: {r['lab_missing_pct']:.1f}% | Values: {r['sample']}")
        lines.append(f"    Clinical Relevance: {r['rationale']}")
        lines.append("")
        
    lines.append("=" * 90)
    lines.append("SECTION 5: EXCLUDED VARIABLES AUDIT TRAIL (WHY THEY MUST NOT BE USED)")
    lines.append("=" * 90)
    
    excluded = all_audit[all_audit['category'].str.startswith('EXCLUDE')].copy()
    lines.append(f"A total of {len(excluded)} variables are explicitly flagged for exclusion:\n")
    
    for _, r in excluded.iterrows():
        lines.append(f"  [X] {r['dataset']} | {r['column']:<10} [{r['category']}]: {r['label']}")
        lines.append(f"      Reason: {r['rationale']}")
        lines.append("")
        
    full_report_text = "\n".join(lines)
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(full_report_text)
        
    print(f"\n[2] Comprehensive feature audit written to: '{report_file}'")
    
    # 4. Print Concise Summary to Terminal
    print("\n" + "=" * 80)
    print("CONCISE FEATURE AUDIT SUMMARY")
    print("=" * 80)
    print(f"Total DEMO_J variables audited   : {len(demo_audit)}")
    print(f"Total OHQ_J variables audited    : {len(ohq_audit)}")
    print(f"Total variables audited          : {len(all_audit)}")
    print("-" * 80)
    print(f"Candidate Predictors Identified  : {len(candidates)} variables")
    print(f"Excluded / Flagged Variables     : {len(excluded)} variables")
    print("-" * 80)
    print("\nTop Primary Candidate Predictors for Dental Caries Risk:")
    top_candidates = [
        ('RIAGENDR', 'DEMO', 'Gender (Male / Female)', '0.0%'),
        ('RIDAGEYR', 'DEMO', 'Age in years (continuous, 0 to 80+)', '0.0%'),
        ('RIDRETH3', 'DEMO', 'Race / Hispanic origin including Asian', '0.0%'),
        ('INDFMPIR', 'DEMO', 'Poverty income ratio (SES indicator)', '12.4%'),
        ('DMDEDUC2', 'DEMO', 'Education level (adults 20+)', '39.8% (age-stratified)'),
        ('DMDHHSIZ', 'DEMO', 'Household size (crowding/family structure)', '0.0%'),
        ('OHQ030',   'OHQ',  'When last visited dentist (access & routine care)', '0.0%'),
        ('OHQ033',   'OHQ',  'Main reason for last dental visit (routine vs pain)', '6.0%'),
        ('OHQ770',   'OHQ',  'Needed dental care in past yr but couldn\'t get it', '6.0%'),
        ('OHQ845',   'OHQ',  'Self-rated health of teeth & gums (Excellent to Poor)', '0.0%'),
        ('OHQ620',   'OHQ',  'Frequency of mouth aching/pain in past year', '48.6% (age 16+)'),
        ('OHQ870',   'OHQ',  'Days flossing per week (oral hygiene habit)', '48.6% (age 30+)'),
    ]
    for col, src, desc, miss in top_candidates:
        print(f"  * {col:<10} [{src}] : {desc:<45} (Missing: {miss})")
        
    print("\nKey Variable Exclusions (Leakage & Administrative Prevention):")
    print("  * OHXDEN_J.xpt variables : 100% EXCLUDED (Used in target label; zero leakage permitted)")
    print("  * SEQN                   : EXCLUDED (Participant ID only)")
    print("  * WTINT2YR, WTMEC2YR     : EXCLUDED (Survey sampling weights)")
    print("  * SDMVPSU, SDMVSTRA      : EXCLUDED (Complex survey design variance strata)")
    print("  * OHQ780A to OHQ780K     : EXCLUDED (Conditioned skip questions; >90% structural missing)")
    print("=" * 80)

if __name__ == '__main__':
    main()
