import json
import sqlite3
import pathlib
from pdf_extractor.config import settings

def save_to_jsonl(data: dict, output_filename: str = "gold_metrics.jsonl"):
    """
    Appends the validated dictionary to a JSON Lines file.
    JSONL is highly efficient for data lake ingestion.
    """
    output_dir = pathlib.Path(settings.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = output_dir / output_filename
    
    # Append mode ('a') ensures we build a historical dataset over time
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(data) + "\n")
        
    return file_path

def save_to_sqlite(data: dict, db_filename: str = "gold_metrics.db"):
    """
    Inserts the validated dictionary into a local SQLite database.
    This mimics a relational Data Warehouse ready for BI dashboard querying.
    """
    output_dir = pathlib.Path(settings.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    db_path = output_dir / db_filename
    
    # Connect to SQLite (creates the file if it doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create the Gold table dynamically if it doesn't exist
    columns = ", ".join([f"{key} TEXT" if isinstance(val, str) else f"{key} REAL" for key, val in data.items()])
    create_table_sql = f"CREATE TABLE IF NOT EXISTS financial_metrics ({columns})"
    cursor.execute(create_table_sql)
    
    # Insert the parsed data
    placeholders = ", ".join(["?" for _ in data])
    insert_sql = f"INSERT INTO financial_metrics ({', '.join(data.keys())}) VALUES ({placeholders})"
    
    cursor.execute(insert_sql, tuple(data.values()))
    conn.commit()
    conn.close()
    
    return db_path