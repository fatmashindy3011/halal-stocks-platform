"""Executes schema.sql on MySQL to create the database and tables, then seeds the companies directory.
Usage (one-time after configuring .env or DB_PASSWORD): python setup_db.py
"""
import os

import mysql.connector

from companies_data import SEED_COMPANIES
from database import DB_CONFIG, Database

SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")

with open(SCHEMA_PATH, encoding="utf-8") as f:
    statements = [s.strip() for s in f.read().split(";") if s.strip()]

config = {key: value for key, value in DB_CONFIG.items() if key != "database"}

conn = mysql.connector.connect(**config)
cursor = conn.cursor()
for statement in statements:
    cursor.execute(statement)
    print("OK:", statement.splitlines()[0][:65])
conn.commit()
conn.close()

db = Database(backend="mysql")
db.seed_companies(SEED_COMPANIES)
stats = db.get_company_stats()
print(f"Database and tables are ready — seeded {stats['total']} companies into Companies table.")
