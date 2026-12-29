import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
import pandas as pd

load_dotenv()
FILE_PATH = Path("./assets/dataset/RecallsFile_cleaned.csv")
URL = f"mysql+mysqlconnector://{os.getenv("USER")}:{os.getenv("PASSWORD")}@{os.getenv("HOST")}:{os.getenv("PORT")}/{os.getenv("DATABASE")}?charset=utf8mb4"
ENGINE = create_engine(URL)

df = pd.read_csv(FILE_PATH)

# Type
# Hard code because the description is from official document
CODE = ["R", "RM", "RCOMP", "RCT", "RPT", "RSPV", "RTW", "RPC"]
DESCRIPTION = [
    "for cars, HGV’s and PSV’s",
    "for motorcycles",
    "for components, primarily aftermarket",
    "for a large commercial trailer, above 3500kg gross vehicle weight",
    "for light trailers, including caravans",
    "for special purpose vehicles",
    "for wheels and tyre",
    "for pedal cycles, which is now handled by Trading Standards"
]
assert len(CODE) == len(DESCRIPTION)
type_df = pd.DataFrame({
    "code": CODE,
    "description": DESCRIPTION
})
type_df.to_sql(
    name="Type",
    con=ENGINE,
    if_exists="append",
    index=False,
        method="multi"
)

# Make
df["Make"] = df["Make"].str.upper()
make_df = df[["Make"]].drop_duplicates().rename(columns={"Make": "name"})
make_df.to_sql(
    name="Make",
    con=ENGINE,
    if_exists="append",
    index=False,
    method="multi",
    chunksize=500
)

# Model
