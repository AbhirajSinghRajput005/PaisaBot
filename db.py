import sqlite3
import os

DB_PATH = "transactions.db"

def init_db():
    """Initialize the SQLite database and create the transactions table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_message TEXT UNIQUE,
            amount REAL,
            type TEXT,
            date TEXT,
            entity TEXT,
            category TEXT
        )
    ''')
    conn.commit()
    conn.close()
    print("Database initialized successfully.")

def insert_transaction(raw_message, amount, t_type, date, entity, category):
    """Insert a single parsed and classified transaction into the database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO transactions (raw_message, amount, type, date, entity, category)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (raw_message, amount, t_type, date, entity, category))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Ignore duplicate SMS messages based on raw_message UNIQUE constraint
        return False
    finally:
        conn.close()

def get_all_transactions():
    """Retrieve all transactions from the database as a list of dictionaries."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM transactions ORDER BY date DESC')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

if __name__ == "__main__":
    init_db()
