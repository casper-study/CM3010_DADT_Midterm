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

# Rename columns to fit the database's column name
df = df.rename(columns=lambda col: col.strip().lower().replace(" ", "_"))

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
    "for pedal cycles, which is now handled by Trading Standards",
]
assert len(CODE) == len(DESCRIPTION)
type_df = pd.DataFrame({"code": CODE, "description": DESCRIPTION})
type_df.to_sql(name="Type", con=ENGINE, if_exists="append", index=False, method="multi")

# Make
df["make"] = df["make"].str.upper()
make_df = df[["make"]].drop_duplicates().rename(columns={"make": "name"})
make_df.to_sql(
    name="Make",
    con=ENGINE,
    if_exists="append",
    index=False,
    method="multi",
    chunksize=500,
)

# Model
df["model"] = df["model"].str.upper()
model_df = df[["make", "model"]].dropna(subset=["model"]).drop_duplicates()

# Convert "make" to "make_id"
make_map = pd.read_sql("SELECT id, name FROM Make", con=ENGINE).set_index("name")["id"]
model_df["make"] = model_df["make"].map(make_map)

model_df = model_df.rename(columns={"make": "make_id", "model": "name"})
assert model_df["make_id"].notna().all()
model_df.to_sql(
    name="Model",
    con=ENGINE,
    if_exists="append",
    index=False,
    method="multi",
    chunksize=500,
)

# Recall
cols = [
    "recalls_number",
    "launch_date",
    "concern",
    "defect",
    "remedy",
    "manufacturer_ref",
    "make",
    "type_code",
]
recall_df = df[cols].drop_duplicates().copy()
recall_df["make"] = recall_df["make"].map(make_map)
recall_df = recall_df.rename(
    columns={"recalls_number": "recall_number", "make": "make_id", "type_code": "type"}
)
assert recall_df["make_id"].notna().all()
assert recall_df["recall_number"].is_unique
recall_df.to_sql(
    name="Recall",
    con=ENGINE,
    if_exists="append",
    index=False,
    method="multi",
    chunksize=500,
)

# Recall Batches
cols = [
    "recalls_number",
    "vehicle_numbers",
    "build_start",
    "build_end",
    "model",
    "make",
]
recall_batch_df = df[cols].copy()

# Convert "model" to "model_id"
# because models from different brand might using a same name
# we need to import "make" to identify which brand it comes from
recall_batch_df["make_id"] = recall_batch_df["make"].map(make_map)
model_db = pd.read_sql("SELECT id AS model_id, make_id, name AS model FROM Model", con=ENGINE)
recall_batch_df = recall_batch_df.merge(
    model_db, on=["make_id", "model"], how="left", validate="many_to_one"
)
assert recall_batch_df.loc[recall_batch_df["model"].notna(), "model_id"].notna().all()
recall_batch_df["model_id"] = recall_batch_df["model_id"].astype("Int64")
recall_batch_df = recall_batch_df.drop(columns=["make", "make_id", "model"])

# Insert batch sequence
recall_batch_df["batch_sequence"] = (
    recall_batch_df.groupby("recalls_number").cumcount() + 1
)

recall_batch_df["vehicle_numbers"] = recall_batch_df["vehicle_numbers"].astype("Int64")
recall_batch_df = recall_batch_df.rename(
    columns={"recalls_number": "recall_number", "vehicle_numbers": "vehicle_number"}
)
recall_batch_df.to_sql(
    name="Recall_Batch",
    con=ENGINE,
    if_exists="append",
    index=False,
    method="multi",
    chunksize=500,
)
