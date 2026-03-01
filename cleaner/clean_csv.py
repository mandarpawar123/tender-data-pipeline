import os
import pandas as pd
from datetime import datetime

# Step 1: Simple fixed path
data_folder = r"D:\tender_pipeline\csv\raw_csv"
output_folder = r"D:\tender_pipeline\csv\cleaned_csv"

# Step 2: Find europa CSV
csv_files = [
    f for f in os.listdir(data_folder)
    if f.endswith(".csv") and "europa" in f.lower()
]

if not csv_files:
    print("No europa CSV file found.")
    exit()

file_path = os.path.join(data_folder, csv_files[0])
print("Processing:", file_path)

# Step 3: Read CSV safely
df = pd.read_csv(file_path, encoding="utf-8", on_bad_lines="skip")

print(df["PublicationDate"].dtype)

print(df["PublicationDate"].dropna())

# Step 4: Clean PublicationDate
if "PublicationDate" in df.columns:
    df["PublicationDate"] = (
        df["PublicationDate"]
        .astype(str)
        .str.split("+").str[0]
        .str.replace("Z", "", regex=False)
    )
    df["PublicationDate"] = pd.to_datetime(
        df["PublicationDate"],
        errors="coerce"
    )

# Step 5: Clean Deadline
if "Deadline" in df.columns:
    df["Deadline"] = (
        df["Deadline"]
        .astype(str)
        .str.split("+").str[0]
        .str.replace("Z", "", regex=False)
    )
    df["Deadline"] = pd.to_datetime(
        df["Deadline"],
        errors="coerce"
    )

# Step 6: Create Unique File Name
current_time = datetime.now().strftime("%Y%m%d_%H%M%S")

# Fetch notice_id safely
if "notice_id" in df.columns and not df.empty:
    notice_id = str(df["notice_id"].iloc[0])
else:
    notice_id = "no_notice"

# Clean notice_id for filename safety
notice_id = notice_id.replace("/", "_").replace("\\", "_")

file_name = f"europa_clean_{current_time}_{notice_id}.csv"

output_file = os.path.join(output_folder, file_name)

# Save clean file
df.to_csv(output_file, index=False)

print("Clean file saved:", output_file)
