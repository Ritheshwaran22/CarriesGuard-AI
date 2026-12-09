import os
import sys
import pandas as pd

def decode_if_bytes(val):
    """Safely decode byte strings and normalize empty/missing values for readable display."""
    if isinstance(val, bytes):
        decoded = val.decode('utf-8', errors='replace').strip()
        return decoded if decoded != '' else '<BLANK_STRING>'
    if pd.isna(val):
        return '<MISSING_NaN>'
    return val

def main():
    file_path = os.path.join('dataset', 'OHXDEN_J.xpt')
    
    print("=" * 80)
    print("CARIESGUARD AI — NHANES 2017–2018 DENTAL CARIES LABEL INSPECTION")
    print("=" * 80)
    
    if not os.path.exists(file_path):
        print(f"ERROR: File not found at '{file_path}'")
        sys.exit(1)
        
    print(f"\n[1] Loading dataset: '{file_path}' ...")
    
    # Load dataset using pandas
    try:
        # Check if pyreadstat is available, else fallback to pd.read_sas
        import pyreadstat
        df, meta = pyreadstat.read_xport(file_path)
        print("Loaded successfully via pyreadstat.")
    except Exception:
        df = pd.read_sas(file_path, format='xport')
        print("Loaded successfully via pandas.read_sas(format='xport').")
        
    total_participants = len(df)
    print(f"Total rows (participants): {total_participants}")
    print(f"Total columns: {len(df.columns)}")
    
    print("\n" + "=" * 80)
    print("[2] PARTICIPANT COUNTS & EXAMINATION STATUS (OHDEXSTS & OHDDESTS)")
    print("=" * 80)
    
    # Official NHANES Codebook Mappings
    EXAM_STATUS_MAP = {
        1.0: "1 = Complete",
        2.0: "2 = Partial",
        3.0: "3 = Not Done",
    }
    
    # OHDEXSTS: Overall Oral Health Exam Status
    print("\n--- OHDEXSTS: Overall Oral Health Exam Status ---")
    if 'OHDEXSTS' in df.columns:
        ohdexsts_counts = df['OHDEXSTS'].value_counts(dropna=False).sort_index()
        for val, count in ohdexsts_counts.items():
            label = EXAM_STATUS_MAP.get(val, f"{val}") if not pd.isna(val) else "<MISSING_NaN>"
            pct = (count / total_participants) * 100
            print(f"  {label:<20}: {count:>5} ({pct:>5.2f}%)")
    else:
        print("  Column 'OHDEXSTS' not present.")
        
    # OHDDESTS: Dentition Status Code
    print("\n--- OHDDESTS: Dentition Status Code ---")
    if 'OHDDESTS' in df.columns:
        ohddests_counts = df['OHDDESTS'].value_counts(dropna=False).sort_index()
        for val, count in ohddests_counts.items():
            label = EXAM_STATUS_MAP.get(val, f"{val}") if not pd.isna(val) else "<MISSING_NaN>"
            pct = (count / total_participants) * 100
            print(f"  {label:<20}: {count:>5} ({pct:>5.2f}%)")
    else:
        print("  Column 'OHDDESTS' not present.")
        
    completed_dentition = (df['OHDDESTS'] == 1.0).sum() if 'OHDDESTS' in df.columns else 0
    print(f"\nSummary of Examination Status:")
    print(f"  Total participants in dataset              : {total_participants}")
    print(f"  Participants with Complete Dentition Exam  : {completed_dentition} ({(completed_dentition/total_participants)*100:.2f}%)")
    print(f"  Participants with Incomplete/No Exam       : {total_participants - completed_dentition} ({((total_participants-completed_dentition)/total_participants)*100:.2f}%)")
    
    print("\n" + "=" * 80)
    print("[3] WHOLE-MOUTH ROOT CARIES ASSESSMENT (OHXRCAR)")
    print("=" * 80)
    
    ROOT_CARIES_MAP = {
        1.0: "1 = Root caries detected",
        2.0: "2 = Root caries not detected",
        9.0: "9 = Cannot be assessed",
    }
    
    if 'OHXRCAR' in df.columns:
        rcar_counts = df['OHXRCAR'].value_counts(dropna=False)
        for val, count in rcar_counts.items():
            if pd.isna(val):
                label = "<MISSING_NaN> (Aged <18 or no exam)"
            else:
                label = ROOT_CARIES_MAP.get(val, f"{val}")
            pct = (count / total_participants) * 100
            print(f"  {label:<40}: {count:>5} ({pct:>5.2f}%)")
    else:
        print("  Column 'OHXRCAR' not present in dataset.")
        
    print("\n" + "=" * 80)
    print("[4] IDENTIFIED CORONAL CARIES TOOTH CONDITION COLUMNS (*CTC)")
    print("=" * 80)
    
    ctc_cols = [c for c in df.columns if c.endswith('CTC')]
    ctc_cols.sort()
    print(f"Identified {len(ctc_cols)} columns ending in 'CTC':")
    print("  " + ", ".join(ctc_cols))
    print("\n(Note: NHANES examines 28 teeth for coronal caries; 3rd molars/wisdom teeth #1, #16, #17, #32 are excluded.)")
    
    # Decode byte strings in CTC columns for readable processing
    decoded_ctc = pd.DataFrame(index=df.index)
    for col in ctc_cols:
        decoded_ctc[col] = df[col].apply(decode_if_bytes)
        
    # Aggregate frequency across all 28 teeth
    all_tooth_values = []
    for col in ctc_cols:
        all_tooth_values.extend(decoded_ctc[col].tolist())
    all_tooth_series = pd.Series(all_tooth_values)
    
    print("\n" + "-" * 80)
    print("OVERALL AGGREGATE DISTRIBUTION ACROSS ALL 28 TEETH COMBINED")
    print(f"Total tooth-level assessments evaluated: {len(all_tooth_series):,} (28 teeth × {total_participants:,} participants)")
    print("-" * 80)
    agg_counts = all_tooth_series.value_counts(dropna=False)
    for val, count in agg_counts.items():
        pct = (count / len(all_tooth_series)) * 100
        print(f"  Code '{val:<14}': {count:>8,} occurrences ({pct:>6.2f}%)")
        
    print("\n" + "-" * 80)
    print("PER-COLUMN FREQUENCY COUNTS FOR EVERY IDENTIFIED CTC COLUMN (INCLUDING MISSING)")
    print("-" * 80)
    
    for col in ctc_cols:
        counts = decoded_ctc[col].value_counts(dropna=False)
        print(f"\n>>> Column: {col} (Tooth #{col[3:5]})")
        for val, count in counts.items():
            pct = (count / total_participants) * 100
            print(f"    Code {val:<16}: {count:>5} ({pct:>5.2f}%)")
            
    print("\n" + "=" * 80)
    print("INSPECTION COMPLETE")
    print("=" * 80)

if __name__ == '__main__':
    main()

