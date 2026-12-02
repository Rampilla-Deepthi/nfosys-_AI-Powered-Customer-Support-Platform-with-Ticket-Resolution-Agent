
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns
import os

from datetime import datetime, timezone
from zoneinfo import ZoneInfo


# Database path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "supportpilot.db")

# Chart storage folder
CHART_DIR = os.path.join(BASE_DIR, "static", "charts")
os.makedirs(CHART_DIR, exist_ok=True)


def get_ticket_data():

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        "SELECT * FROM tickets",
        conn
    )

    conn.close()

    return df


def get_dashboard_stats():

    df = get_ticket_data()

    if df.empty:
        return {
            "total": 0,
            "resolved": 0,
            "pending": 0,
            "escalated": 0,
            "retrieval_success_rate": 0,
            "resolution_rate": 0,
            "average_response_time": 0,
            "average_database_save_time": 0,
            "average_total_processing_time": 0
        }

    # Ticket statistics
    total = len(df)

    resolved = int((df["status"] == "Resolved").sum())
    pending = int((df["status"] == "Pending").sum())
    escalated = int((df["status"] == "Escalated").sum())

    # Retrieval success rate
    retrieval_data = df["retrieval_success"].dropna()

    retrieval_success_rate = (
        round(retrieval_data.mean() * 100, 2)
        if len(retrieval_data) > 0 else 0
    )

    # Resolution rate
    resolution_rate = round(
        (resolved / total) * 100, 2
    )

    # Average RAG response time
    response_data = df["response_time"].dropna()

    average_response_time = (
        round(response_data.mean(), 4)
        if len(response_data) > 0 else 0
    )

    # Average database save time
    database_data = df["database_save_time"].dropna()

    average_database_save_time = (
        round(database_data.mean(), 4)
        if len(database_data) > 0 else 0
    )

    # Average total processing time
    total_data = df["total_processing_time"].dropna()

    average_total_processing_time = (
        round(total_data.mean(), 4)
        if len(total_data) > 0 else 0
    )

    return {
        "total": total,
        "resolved": resolved,
        "pending": pending,
        "escalated": escalated,
        "retrieval_success_rate": retrieval_success_rate,
        "resolution_rate": resolution_rate,
        "average_response_time": average_response_time,
        "average_database_save_time": average_database_save_time,
        "average_total_processing_time": average_total_processing_time
    }


def get_recent_tickets(hours):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, subject, category, priority,
               severity, status, created_at
        FROM tickets
        WHERE created_at >= datetime('now', ?)
          AND created_at IS NOT NULL
        ORDER BY created_at DESC
    """, (f"-{int(hours)} hours",))

    rows = cursor.fetchall()
    conn.close()

    tickets = []

    for row in rows:

        ticket = {
            "id": row[0],
            "subject": row[1],
            "category": row[2],
            "priority": row[3],
            "severity": row[4],
            "status": row[5],
            "created_at": row[6]
        }

        if ticket["created_at"]:
            utc_time = datetime.strptime(
                ticket["created_at"], "%Y-%m-%d %H:%M:%S"
            ).replace(tzinfo=timezone.utc)

            ist_time = utc_time.astimezone(
                ZoneInfo("Asia/Kolkata")
            )

            ticket["created_at_ist"] = ist_time.strftime(
                "%d-%m-%Y %I:%M %p"
            )

        tickets.append(ticket)

    return tickets


def generate_charts():

    df = get_ticket_data()

    if df.empty:
        return

    sns.set_theme(style="whitegrid")

    # 1. Tickets by Category
    plt.figure(figsize=(9, 5))
    sns.countplot(
        data=df,
        y="category",
        order=df["category"].value_counts().index
    )
    plt.title("Tickets by Category")
    plt.xlabel("Number of Tickets")
    plt.ylabel("Category")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "category.png"))
    plt.close()

    # 2. Tickets by Priority
    plt.figure(figsize=(7, 5))
    sns.countplot(
        data=df,
        x="priority",
        order=df["priority"].value_counts().index
    )
    plt.title("Tickets by Priority")
    plt.xlabel("Priority")
    plt.ylabel("Number of Tickets")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "priority.png"))
    plt.close()

    # 3. Tickets by Status
    plt.figure(figsize=(7, 5))
    status_counts = df["status"].value_counts()

    plt.pie(
        status_counts,
        labels=status_counts.index,
        autopct="%1.1f%%",
        startangle=90
    )
    plt.title("Ticket Resolution Status")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "status.png"))
    plt.close()

    # 4. Tickets by Severity
    plt.figure(figsize=(7, 5))
    sns.countplot(
        data=df,
        x="severity",
        order=df["severity"].value_counts().index
    )
    plt.title("Tickets by Severity")
    plt.xlabel("Severity")
    plt.ylabel("Number of Tickets")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_DIR, "severity.png"))
    plt.close()
