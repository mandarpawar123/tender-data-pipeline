# Tender Data Pipeline

## 📌 Project Overview
This project extracts tender data, processes CPV codes, cleans data using Pandas, and loads it into MySQL.

## ⚙️ Tech Stack
- Python
- Pandas
- MySQL
- XML Parsing

## 🔄 Features
- Extracts tender data
- Removes duplicates
- Converts dates properly
- Inserts into MySQL with upsert logic
- Handles large CPV strings

## 🚀 How to Run

1. Install dependencies:
   pip install -r requirements.txt

2. Update MySQL credentials in script

3. Run:
   python csv_to_mysql.py

## 🔮 Future Improvements
- Add scheduler (cron / Airflow)
- Add logging system
- Dockerize pipeline
