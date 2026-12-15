import csv
import os
import sqlite3

CSV_FILE = "users.csv"
DB_FILE = "users.db"


def create_sample_csv(csv_path: str = CSV_FILE) -> None:
    """Create a sample users.csv if one does not already exist."""
    if os.path.exists(csv_path):
        return
    sample_rows = [
        ["name", "email", "role"],
        ["Aarav Sharma", "aarav.sharma@example.com", "Security Analyst"],
        ["Priya Nair", "priya.nair@example.com", "ML Engineer"],
        ["Rohan Verma", "rohan.verma@example.com", "Backend Developer"],
        ["Sneha Iyer", "sneha.iyer@example.com", "DevSecOps Engineer"],
    ]
    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(sample_rows)
    print(f"Created sample CSV: {csv_path}")


def import_csv_to_sqlite(csv_path: str = CSV_FILE, db_path: str = DB_FILE) -> int:
    """Read user records from CSV and insert them into SQLite."""
    valid_users = []
    with open(csv_path, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()
            role = (row.get("role") or "User").strip()
            if name and email and "@" in email:
                valid_users.append((name, email, role))

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                role TEXT
            )
        """)
        cursor.executemany(
            "INSERT OR IGNORE INTO users (name, email, role) VALUES (?, ?, ?)",
            valid_users,
        )
        conn.commit()
        return cursor.rowcount


def display_users(db_path: str = DB_FILE) -> None:
    """Display all users stored in the SQLite database."""
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, email, role FROM users")
        rows = cursor.fetchall()

    print(f"\n{'ID':<4} {'Name':<20} {'Email':<30} {'Role'}")
    print("-" * 75)
    for row_id, name, email, role in rows:
        print(f"{row_id:<4} {name:<20} {email:<30} {role}")


if __name__ == "__main__":
    create_sample_csv()
    inserted = import_csv_to_sqlite()
    print(f"Newly inserted rows: {inserted}")
    display_users()