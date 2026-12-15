from pathlib import Path
import pandas as pd

RAW_PATH = Path("./assets/dataset/RecallsFile.csv")
OUTPUT_PATH = Path("./assets/dataset/RecallsFile_cleaned.csv")

def _read_and_validate(path: Path) -> pd.DataFrame:
    """
    Import raw data and validate it.
    
    Args:
    path: A Path object from pathlib which storge path of the raw data
    """
    
    # Read CSV
    df = pd.read_csv(path, dtype=str, encoding="utf-8", encoding_errors="replace")

    # Validate VIN code to complies ToU
    assert df["VIN Start"].isna().all() and df["Vin End"].isna().all()

    # Validate guesses
    # "Recalls Model Information" and "Model" are always same value
    assert (df["Recalls Model Information"].fillna("") == df["Model"].fillna("")).all()
    
    # Validate existing vehicle type code from official documentation and Add type codes as a new column
    # "R", "RM", "RSPV", "RCOMP", "RPT", "RTW", "RCT", "RPC"
    types = ["R", "RM", "RSPV", "RCOMP", "RPT", "RTW", "RCT", "RPC"]
    codes = [v[0] for v in df["Recalls Number"].str.split("/").values]
    for c in codes:
        assert c in types
    df["Type Code"] = pd.Series(codes)

    return df.drop(columns=["VIN Start", "Vin End", "Recalls Model Information"])

def _fix_legacy_issues(df: pd.DataFrame) -> pd.DataFrame:
    """
    There are 2 exceptions from 1992 to 1993 (found by AI).
    These exceptions seen to be broke to different rows because the word limitation of the system.
    """
    # 1. Recalls Number: R/1992/032
    # Extract these four rows
    df_extract = df[df["Recalls Number"] == "R/1992/032"].copy()
    df_new = df.drop(df_extract.index).reset_index(drop=True)
    models = ["TRANSPORTER", "CARAVELLE"]
    new_rows = []
    for model in models:
        defect1 = df_extract[df_extract["Model"] == model]["Defect"].iloc[1].replace("a) ", "")
        defect2 = df_extract[df_extract["Model"] == model]["Defect"].iloc[0].replace("b) ", "")
        defect = f"{defect1} {defect2}"
        
        remedy1 = df_extract[df_extract["Model"] == model]["Remedy"].iloc[1].replace("a) ", "")
        remedy2 = df_extract[df_extract["Model"] == model]["Remedy"].iloc[0].replace("b) ", "")
        remedy = f"{remedy1} {remedy2}"
        
        new_row = df_extract.iloc[0].copy()
        new_row["Defect"] = defect
        new_row["Remedy"] = remedy
        new_row["Model"] = model
        new_rows.append(new_row)
    
    df_new = pd.concat([df_new, pd.DataFrame(new_rows)], ignore_index=True)
    
    # 2. Recalls Number: RCOMP/93/002
    df_extract = df_new[df_new["Recalls Number"] == "RCOMP/93/002"].copy()
    df_new = df_new.drop(df_extract.index).reset_index(drop=True)

    remedy1 = df_extract["Remedy"].iloc[1]
    remedy2 = df_extract["Remedy"].iloc[0].replace("(Continued)", "")
    remedy = f"{remedy1} {remedy2}"
    
    new_row = df_extract.iloc[1].copy()
    new_row["Remedy"] = remedy

    df_new = pd.concat([df_new, pd.DataFrame([new_row])], ignore_index=True)
    
    return df_new

def _sanitize(df: pd.DataFrame) -> pd.DataFrame:
    df_new = df.copy()
    
    # Standardize the text format
    for col in df_new.columns:
        # Remove ambiguous unicode characters (analysis by AI)
        df_new[col] = df_new[col].str.replace("\ufffds ", "'s ")
        df_new[col] = df_new[col].str.replace("\ufffd", " ")
        
        df_new[col] = df_new[col].str.strip()
        df_new[col] = df_new[col].str.replace(r"\s+", " ", regex=True) # Convert multiple whitespace to single
    
    df_new = df_new.replace("", pd.NA)
    
    return df_new.drop_duplicates().reset_index(drop=True)

def _formalize(df: pd.DataFrame) -> pd.DataFrame:
    df_new = df.copy()
    
    # Date
    cols = ["Launch Date", "Build Start", "Build End"]
    for col in cols:
        df_new[col] = pd.to_datetime(df_new[col], format="%d/%m/%Y", errors="raise")
    
    # Set build dates which start is larger than end to NA
    condition = df_new["Build Start"] > df_new["Build End"]
    df_new.loc[condition, ["Build Start", "Build End"]] = pd.NA
    
    # Integer
    df_new["Vehicle Numbers"] = pd.to_numeric(df_new["Vehicle Numbers"], errors="raise").astype("Int64")
    
    return df_new

if __name__ == "__main__":
    df = _read_and_validate(RAW_PATH)
    df = _fix_legacy_issues(df)
    df = _sanitize(df)
    df = _formalize(df)
    df.to_csv(OUTPUT_PATH, index=False)