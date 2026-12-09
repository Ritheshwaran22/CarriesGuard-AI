import os
import sys
import pandas as pd

def normalize_val(val):
    """Normalize byte strings and whitespace; return clean string."""
    if isinstance(val, bytes):
        return val.decode('utf-8', errors='replace').strip()
    if pd.isna(val):
        return ''
    return str(val).strip()

def main():
    input_file = os.path.join('dataset', 'OHXDEN_J.xpt')
    output_dir = os.path.join('data', 'processed')
    output_csv = os.path.join(output_dir, 'caries_labels.csv')
    report_file = os.path.join(output_dir, 'label_construction_report.txt')
    
    os.makedirs(output_dir, exist_ok=True)
    
    print("=" * 80)
    print("CARIESGUARD AI — PARTICIPANT-LEVEL UNTREATED CORONAL CARIES LABEL CREATION")
    print("=" * 80)
    
    if not os.path.exists(input_file):
        print(f"ERROR: Dataset file not found at '{input_file}'")
        sys.exit(1)
        
    print(f"\n[1] Loading '{input_file}' ...")
    try:
        import pyreadstat
        df, _ = pyreadstat.read_xport(input_file)
    except Exception:
        df = pd.read_sas(input_file, format='xport')
        
    total_original = len(df)
    df['SEQN'] = df['SEQN'].astype(int)
    print(f"Loaded {total_original:,} original participants across {len(df.columns)} columns.")
    
    # Identify the 28 coronal tooth condition columns
    ctc_cols = sorted([c for c in df.columns if c.endswith('CTC')])
    print(f"Identified {len(ctc_cols)} tooth condition (*CTC) columns: {ctc_cols[0]} to {ctc_cols[-1]}")
    
    # Step 1: Filter by completed dentition exam status (OHDDESTS == 1)
    complete_exam_mask = (df['OHDDESTS'] == 1.0)
    participants_completed_exam = int(complete_exam_mask.sum())
    participants_excluded_incomplete = int((~complete_exam_mask).sum())
    
    df_complete = df[complete_exam_mask].copy()
    
    # Step 2: Normalize all 28 CTC columns (decode bytes, strip whitespace)
    for col in ctc_cols:
        df_complete[col] = df_complete[col].apply(normalize_val)
        
    # Step 3: Determine presence of active untreated coronal caries ('K' or 'Z')
    # K = Primary tooth with dental carious surface condition
    # Z = Permanent tooth with dental carious surface condition
    has_caries_mask = df_complete[ctc_cols].isin(['K', 'Z']).any(axis=1)
    
    # Step 4: Identify uncertain records among participants with NO detected caries
    # A participant without K or Z cannot be confidently labeled negative if any tooth
    # is unassessable ('Y' = Tooth present, condition cannot be assessed) or blank/missing ('')
    has_uncertain_tooth = df_complete[ctc_cols].isin(['Y', '']).any(axis=1)
    
    # Uncertain participants: No K/Z, but has unassessable tooth
    uncertain_mask = (~has_caries_mask) & has_uncertain_tooth
    participants_excluded_uncertain = int(uncertain_mask.sum())
    
    # Confirmed negative participants: Complete exam, no K/Z, and all teeth assessed
    confirmed_negative_mask = (~has_caries_mask) & (~has_uncertain_tooth)
    
    # Assign labels
    df_complete['caries_label'] = pd.NA
    df_complete.loc[has_caries_mask, 'caries_label'] = 1
    df_complete.loc[confirmed_negative_mask, 'caries_label'] = 0
    
    # Final labelled dataset (excludes uncertain records)
    df_labelled = df_complete[df_complete['caries_label'].notna()].copy()
    df_labelled['caries_label'] = df_labelled['caries_label'].astype(int)
    
    total_labelled = len(df_labelled)
    count_label_1 = int((df_labelled['caries_label'] == 1).sum())
    count_label_0 = int((df_labelled['caries_label'] == 0).sum())
    pct_label_1 = (count_label_1 / total_labelled) * 100
    pct_label_0 = (count_label_0 / total_labelled) * 100
    
    # Confirm uniqueness and no missing labels
    is_unique_seqn = df_labelled['SEQN'].is_unique
    missing_labels_count = int(df_labelled['caries_label'].isna().sum())
    duplicate_count = total_labelled - df_labelled['SEQN'].nunique()
    
    # Save CSV
    output_df = df_labelled[['SEQN', 'caries_label']]
    output_df.to_csv(output_csv, index=False)
    print(f"\n[2] Labelled CSV successfully written to: '{output_csv}'")
    
    # Validation report text
    report_lines = [
        "=" * 80,
        "CARIESGUARD AI — UNTREATED CORONAL CARIES LABEL VALIDATION REPORT",
        "=" * 80,
        f"Source Dataset File                       : {input_file}",
        f"Output Target CSV                         : {output_csv}",
        "-" * 80,
        "PARTICIPANT FILTERING & ACCOUNTING:",
        f"  Total original participants             : {total_original:>6,}",
        f"  Participants with completed exam        : {participants_completed_exam:>6,} ({(participants_completed_exam/total_original)*100:6.2f}%)",
        f"  Excluded due to incomplete exam         : {participants_excluded_incomplete:>6,} ({(participants_excluded_incomplete/total_original)*100:6.2f}%)",
        f"  Excluded due to uncertain tooth values  : {participants_excluded_uncertain:>6,} ({(participants_excluded_uncertain/total_original)*100:6.2f}%)",
        "-" * 80,
        "FINAL TARGET LABEL DISTRIBUTION:",
        f"  Number labelled 1 (Untreated Caries)    : {count_label_1:>6,} ({pct_label_1:6.2f}%)",
        f"  Number labelled 0 (No Untreated Caries) : {count_label_0:>6,} ({pct_label_0:6.2f}%)",
        f"  Total final labelled participants       : {total_labelled:>6,} ({(total_labelled/total_original)*100:6.2f}% of original)",
        "-" * 80,
        "INTEGRITY & DATA QUALITY CHECKS:",
        f"  No participant appears more than once   : {'PASSED (Unique SEQN)' if is_unique_seqn else 'FAILED'}",
        f"  Duplicate SEQN count                    : {duplicate_count}",
        f"  No missing labels remain                : {'PASSED (0 missing)' if missing_labels_count == 0 else f'FAILED ({missing_labels_count} missing)'}",
        f"  Output CSV columns                      : {list(output_df.columns)}",
        "=" * 80,
    ]
    report_text = "\n".join(report_lines)
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report_text)
    print(f"[3] Validation report saved to: '{report_file}'\n")
    
    # Print complete report to console
    print(report_text)

if __name__ == '__main__':
    main()

