import pandas as pd
import mysql.connector
import os

# -----------------------------
# Step 1: Locate latest cleaned CSV
# -----------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN_FOLDER = os.path.join(BASE_DIR, "csv", "cleaned_csv")

print("BASE_DIR:", BASE_DIR)
print("CLEAN_FOLDER:", CLEAN_FOLDER)

if not os.path.exists(CLEAN_FOLDER):
    raise FileNotFoundError(f"Folder not found: {CLEAN_FOLDER}")

csv_files = [
    f for f in os.listdir(CLEAN_FOLDER)
    if f.endswith(".csv") and "europa_clean" in f.lower()
]

if not csv_files:
    raise FileNotFoundError("No cleaned europa CSV found.")

csv_files.sort(reverse=True)
input_file = os.path.join(CLEAN_FOLDER, csv_files[0])

print(f"[INFO] Processing file: {input_file}")


# Convert datetime columns to proper string format for MySQL


# -----------------------------
# Step 2: Read CSV
# -----------------------------
df = pd.read_csv(input_file)

# Normalize column names
df.columns = [c.strip() for c in df.columns]

print("[INFO] Columns found:", df.columns.tolist())
print("[INFO] Rows found:", len(df))

# -----------------------------
# Step 3: Fix date columns (VERY IMPORTANT)
# -----------------------------
df["PublicationDate"] = pd.to_datetime(df["PublicationDate"], errors="coerce").dt.date
df["Deadline"] = pd.to_datetime(df["Deadline"], errors="coerce").dt.date

for col in ["PublicationDate", "Deadline"]:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")
        df[col] = df[col].dt.tz_localize(None)
        df[col] = df[col].dt.date

df = df.where(pd.notnull(df), None)

# -----------------------------
# Step 4: Connect to MySQL
# -----------------------------
print("[INFO] Connecting to MySQL...")

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="yourpassword",
    database="my_tender_db"
)

cursor = connection.cursor()

print("[INFO] Connected to MySQL")

# -----------------------------
# Step 5: Create table
# -----------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS tend (
    id INT AUTO_INCREMENT PRIMARY KEY,
    TenderID VARCHAR(100) UNIQUE,
    NoticeType VARCHAR(100),
    PublicationDate DATE,
    Title TEXT,
    BuyerName VARCHAR(1000),
    Country VARCHAR(100),
    CPVCodes VARCHAR(1000),
    Deadline DATE
)
""")

print("[INFO] Table ready")


# -----------------------------
# Step 6: Prepare insert
# -----------------------------
insert_query = """
INSERT INTO tend 
(TenderID, NoticeType, PublicationDate, Title, BuyerName, Country, CPVCodes, Deadline)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
NoticeType = VALUES(NoticeType),
PublicationDate = VALUES(PublicationDate),
Title = VALUES(Title),
BuyerName = VALUES(BuyerName),
Country = VALUES(Country),
CPVCodes = VALUES(CPVCodes),
Deadline = VALUES(Deadline)
"""

data_to_insert = []

# ⭐ Use records instead of iterrows (stable)
for row in df.to_dict("records"):
    values = (
        None if pd.isna(row.get("TenderID")) else str(row["TenderID"]).strip(),
        None if pd.isna(row.get("NoticeType")) else str(row["NoticeType"]).strip(),
        row.get("PublicationDate"),
        "" if pd.isna(row.get("Title")) else str(row["Title"]).strip(),
        "" if pd.isna(row.get("BuyerName")) else str(row["BuyerName"]).strip(),
        "" if pd.isna(row.get("Country")) else str(row["Country"]).strip(),
        "" if pd.isna(row.get("CPVCodes")) else str(row["CPVCodes"]).strip(),
        row.get("Deadline")
    )
    data_to_insert.append(values)

print(f"[INFO] Records prepared: {len(data_to_insert)}")

# -----------------------------
# Step 7: Insert data
# -----------------------------
if data_to_insert:
    cursor.executemany(insert_query, data_to_insert)
    connection.commit()
    print("[INFO] Insert completed")

# -----------------------------
# Step 8: Close connection
# -----------------------------
cursor.close()
connection.close()

print("[INFO] Pipeline finished successfully")