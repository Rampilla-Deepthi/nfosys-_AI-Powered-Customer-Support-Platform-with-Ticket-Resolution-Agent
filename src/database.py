
import sqlite3
import time


def create_table():

    conn = sqlite3.connect("supportpilot.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            description TEXT,
            category TEXT,
            ticket_type TEXT,
            priority TEXT,
            severity TEXT,
            resolution TEXT,
            status TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            retrieval_success INTEGER,
            response_time REAL,
            database_save_time REAL,
            total_processing_time REAL
        )
    """)

    # Check existing database columns
    cursor.execute("PRAGMA table_info(tickets)")
    columns = [column[1] for column in cursor.fetchall()]

    # Safely migrate older databases
    if "created_at" not in columns:
        cursor.execute("""
            ALTER TABLE tickets ADD COLUMN created_at TEXT
        """)

    if "retrieval_success" not in columns:
        cursor.execute("""
            ALTER TABLE tickets ADD COLUMN retrieval_success INTEGER
        """)

    if "response_time" not in columns:
        cursor.execute("""
            ALTER TABLE tickets ADD COLUMN response_time REAL
        """)

    if "database_save_time" not in columns:
        cursor.execute("""
            ALTER TABLE tickets ADD COLUMN database_save_time REAL
        """)

    if "total_processing_time" not in columns:
        cursor.execute("""
            ALTER TABLE tickets ADD COLUMN total_processing_time REAL
        """)

    conn.commit()
    conn.close()


def save_ticket(subject, description, category, ticket_type,
                priority, severity, resolution,
                retrieval_success=None, response_time=None):

    database_start = time.perf_counter()

    conn = sqlite3.connect("supportpilot.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tickets
        (subject, description, category, ticket_type,
         priority, severity, resolution, status, created_at,
         retrieval_success, response_time,
         database_save_time, total_processing_time)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, ?, ?, ?, ?)
    """, (
        subject, description, category, ticket_type,
        priority, severity, resolution, "Pending",
        retrieval_success, response_time,
        0, 0
    ))

    ticket_id = cursor.lastrowid

    conn.commit()
    conn.close()

    database_save_time = round(
        time.perf_counter() - database_start, 4
    )

    total_processing_time = round(
        (response_time or 0) + database_save_time, 4
    )

    # Update measured database and total processing times
    conn = sqlite3.connect("supportpilot.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tickets
        SET database_save_time = ?,
            total_processing_time = ?
        WHERE id = ?
    """, (
        database_save_time,
        total_processing_time,
        ticket_id
    ))

    conn.commit()
    conn.close()

    return ticket_id


def update_ticket_status(ticket_id, status):

    conn = sqlite3.connect("supportpilot.db")
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tickets SET status = ? WHERE id = ?",
        (status, ticket_id)
    )

    conn.commit()
    conn.close()


def get_all_tickets():

    conn = sqlite3.connect("supportpilot.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tickets ORDER BY id DESC")

    tickets = cursor.fetchall()

    conn.close()

    return tickets
