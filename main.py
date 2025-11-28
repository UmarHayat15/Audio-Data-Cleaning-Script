import pandas as pd

def count_words(text):
    """Count words by splitting text into words."""
    if not isinstance(text, str) or text.strip() == "":
        return 0
    return len(text.split())

# ============================
# LOAD CSV
# ============================
input_file = "8091_new_20251118.csv"
df = pd.read_csv(input_file)
initial_rows = len(df)

# ============================
# REPORT COUNTERS
# ============================
removed_empty_transcription = 0
removed_empty_pashto = 0
removed_empty_roman = 0
removed_empty_english = 0

removed_keyword_transcription = 0
removed_keyword_translation = 0

removed_diff_annotations = 0
removed_diff_eng_pashto_low = 0
removed_diff_eng_pashto_high = 0

# ============================
# REMOVE EMPTY ROWS
# ============================

# Count empties BEFORE filtering
removed_empty_transcription = df["transcription"].isna().sum() + (df["transcription"].str.strip() == "").sum()
removed_empty_pashto = df["gemini_transcriptions_urdu_balochi"].isna().sum() + (df["gemini_transcriptions_urdu_balochi"].str.strip() == "").sum()
removed_empty_roman = df["gemini_transcriptions_roman_balochi"].isna().sum() + (df["gemini_transcriptions_roman_balochi"].str.strip() == "").sum()
removed_empty_english = df["gemini_translations_en"].isna().sum() + (df["gemini_translations_en"].str.strip() == "").sum()

df = df[
    (df["transcription"].notna()) & (df["transcription"].str.strip() != "") &
    (df["gemini_transcriptions_urdu_balochi"].notna()) & (df["gemini_transcriptions_urdu_balochi"].str.strip() != "") &
    (df["gemini_transcriptions_roman_balochi"].notna()) & (df["gemini_transcriptions_roman_balochi"].str.strip() != "") &
    (df["gemini_translations_en"].notna()) & (df["gemini_translations_en"].str.strip() != "")
].copy()

after_empty_cleaning = len(df)

# ============================
# REMOVE ROWS CONTAINING 'transcription'
# ============================

mask_transcription = (
    df["gemini_transcriptions_urdu_balochi"].str.contains("transcription", case=False, na=False) |
    df["gemini_transcriptions_roman_balochi"].str.contains("transcription", case=False, na=False) |
    df["gemini_translations_en"].str.contains("transcription", case=False, na=False)
)

removed_keyword_transcription = mask_transcription.sum()
df = df[~mask_transcription].copy()

after_transcription_keyword = len(df)

# ============================
# REMOVE ROWS CONTAINING 'translation'
# ============================

mask_translation = (
    df["gemini_transcriptions_urdu_balochi"].str.contains("translation", case=False, na=False) |
    df["gemini_transcriptions_roman_balochi"].str.contains("translation", case=False, na=False) |
    df["gemini_translations_en"].str.contains("translation", case=False, na=False)
)

removed_keyword_translation = mask_translation.sum()
df = df[~mask_translation].copy()

after_translation_keyword = len(df)

# ============================
# WORD COUNTS
# ============================

df["annotation_words"] = df["transcription"].apply(count_words)
df["pashto_words"] = df["gemini_transcriptions_urdu_balochi"].apply(count_words)
df["roman_words"] = df["gemini_transcriptions_roman_balochi"].apply(count_words)
df["english_words"] = df["gemini_translations_en"].apply(count_words)

# ============================
# DIFFERENCE CALCULATIONS
# ============================

df["diff_annotations"] = df.apply(
    lambda row: (row["roman_words"] / row["annotation_words"] * 100)
    if row["annotation_words"] > 0 else 0,
    axis=1
)

df["diff_eng_pashto"] = df.apply(
    lambda row: (row["english_words"] / row["pashto_words"] * 100)
    if row["pashto_words"] > 0 else 0,
    axis=1
)

# ============================
# THRESHOLD FILTERING
# ============================

mask_diff_annotations = df["diff_annotations"] > 200
mask_diff_eng_pashto_low = df["diff_eng_pashto"] < 50
mask_diff_eng_pashto_high = df["diff_eng_pashto"] > 200

removed_diff_annotations = mask_diff_annotations.sum()
removed_diff_eng_pashto_low = mask_diff_eng_pashto_low.sum()
removed_diff_eng_pashto_high = mask_diff_eng_pashto_high.sum()

df = df[
    (~mask_diff_annotations) &
    (~mask_diff_eng_pashto_low) &
    (~mask_diff_eng_pashto_high)
].copy()

after_threshold = len(df)

# ============================
# SAVE CLEANED CSV
# ============================
output_file = "8083-data-cleaning.csv"
df.to_csv(output_file, index=False)

# ============================
# GENERATE DETAILED REPORT
# ============================
report_text = f"""
==================== CLEANING REPORT ====================

Input File: {input_file}
Total Rows Before Cleaning: {initial_rows}

----------------------------------------------------------
 EMPTY FIELD REMOVAL
----------------------------------------------------------
Empty annotations rows removed:            {removed_empty_transcription}
Empty standardized gemini pashto rows removed:                   {removed_empty_pashto}
Empty roman rows removed:                    {removed_empty_roman}
Empty english rows removed:                  {removed_empty_english}

Rows after empty-field cleaning:             {after_empty_cleaning}

----------------------------------------------------------
 KEYWORD-BASED REMOVAL
----------------------------------------------------------
Rows containing 'transcription':             {removed_keyword_transcription}
Rows containing 'translation':               {removed_keyword_translation}

Rows after keyword cleaning:                 {after_translation_keyword}

----------------------------------------------------------
 THRESHOLD REMOVAL
----------------------------------------------------------
diff_annotations > 200 removed:              {removed_diff_annotations}
diff_eng_pashto < 50 removed:                {removed_diff_eng_pashto_low}
diff_eng_pashto > 200 removed:               {removed_diff_eng_pashto_high}

Rows after threshold filtering:              {after_threshold}

----------------------------------------------------------
 FINAL OUTPUT
----------------------------------------------------------
Final rows saved:                            {after_threshold}
Output CSV:                                   {output_file}

==========================================================
"""

with open("8091-data-cleaning.txt", "w") as report_file:
    report_file.write(report_text)

print("Cleaning Complete!")
print("Report saved as: 8091-data-cleaning.txt")
print("Output CSV: 8091-data-cleaning.csv")