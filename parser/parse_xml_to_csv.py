import os
import csv
import logging
import xml.etree.ElementTree as ET
from datetime import datetime
from dateutil import parser

# ----------------------------
# Basic Setup
# ----------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XML_FOLDER = os.path.join(BASE_DIR, "data", "Extracted")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "csv","raw_csv")

ns = {
    'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2',
    'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2',
    'efac': 'http://data.europa.eu/p27/eforms-ubl-extension-aggregate-components/1',
    'efbc': 'http://data.europa.eu/p27/eforms-ubl-extension-basic-components/1',
}

logging.basicConfig(level=logging.INFO)

rows = []
first_tender_id = ""

print("Starting XML parsing...")

# ----------------------------
# Read All XML Files
# ----------------------------

for root_dir, dirs, files in os.walk(XML_FOLDER):
    for file in files:
        if file.endswith(".xml"):

            file_path = os.path.join(root_dir, file)

            try:
                tree = ET.parse(file_path)
                root = tree.getroot()
            except Exception as e:
                print(f"Error reading {file}: {e}")
                continue

            # Extract fields directly here (no extra function)
            tender_id = root.findtext(
                './/cbc:ID[@schemeName="notice-id"]',
                default="",
                namespaces=ns
            )

            if tender_id and not first_tender_id:
                first_tender_id = tender_id  # used for filename

            notice_type = root.findtext(
                './/cbc:NoticeTypeCode',
                default="",
                namespaces=ns
            )

            publication_date = root.findtext(
                './/efac:Publication/efbc:PublicationDate',
                default="",
                namespaces=ns
            )

            title = root.findtext(
                './cac:ProcurementProject/cbc:Name',
                default="",
                namespaces=ns
            )

            buyer = root.findtext(
                './/efac:Organization/efac:Company/cac:PartyName/cbc:Name',
                default="",
                namespaces=ns
            )

            country = root.findtext(
                './/efac:Organization/efac:Company/cac:PostalAddress/cac:Country/cbc:IdentificationCode',
                default="",
                namespaces=ns
            )

            cpv_list = root.findall('.//cbc:ItemClassificationCode', namespaces=ns)
            unique_cpv = list(set(c.text.strip() for c in cpv_list if c.text))
            unique_cpv = ";".join(unique_cpv)

            deadline = root.findtext(
                './/cac:TenderSubmissionDeadlinePeriod/cbc:EndDate',
                default="",
                namespaces=ns
            )

            # Format dates simply
            try:
                if publication_date:
                    publication_date = parser.parse(publication_date).strftime("%Y-%m-%d %H:%M:%S")
            except:
                pass

            try:
                if deadline:
                    deadline = parser.parse(deadline).strftime("%Y-%m-%d %H:%M:%S")
            except:
                pass

            rows.append({
                "TenderID": tender_id,
                "NoticeType": notice_type,
                "PublicationDate": publication_date,
                "Title": title,
                "BuyerName": buyer,
                "Country": country,
                "CPVCodes": unique_cpv,
                "Deadline": deadline
            })

print(f"Total records extracted: {len(rows)}")

if not rows:
    print("No data found.")
    exit()

# ----------------------------
# Create Unique File Name
# ----------------------------

today_date = datetime.now().strftime("%Y-%m-%d")

if not first_tender_id:
    first_tender_id = "unknown"

file_name = f"{first_tender_id}-{today_date}-europa.csv"
output_path = os.path.join(OUTPUT_FOLDER, file_name)

# ----------------------------
# Write CSV
# ----------------------------

with open(output_path, "w", newline="", encoding="utf-8") as f:
    headers = [
        "TenderID",
        "NoticeType",
        "PublicationDate",
        "Title",
        "BuyerName",
        "Country",
        "CPVCodes",
        "Deadline"
    ]

    writer = csv.DictWriter(f, fieldnames=headers)
    writer.writeheader()
    writer.writerows(rows)

print(f"CSV created successfully: {output_path}")
