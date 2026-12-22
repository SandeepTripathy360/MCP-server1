"""MCP server for the local expense tracker."""

import sqlite3
from pathlib import Path

from fastmcp import FastMCP

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = _PROJECT_ROOT / "expenses.db"
CATEGORIES_PATH = _PROJECT_ROOT / "categories.json"

mcp = FastMCP("ExpenseTracker")


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )"""
        )


@mcp.tool()
def add_expense(date, amount, category, subcategory="", note=""):
    """Add a new expense entry to the database."""
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (date, amount, category, subcategory, note),
        )
        return {"status": "ok", "id": cursor.lastrowid}


@mcp.tool()
def list_expenses(start_date, end_date):
    """List expense entries within an inclusive date range."""
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """SELECT id, date, amount, category, subcategory, note
               FROM expenses WHERE date BETWEEN ? AND ? ORDER BY id ASC""",
            (start_date, end_date),
        )
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


@mcp.tool()
def summarize(start_date, end_date, category=None):
    """Summarize expenses by category within an inclusive date range."""
    query = """SELECT category, SUM(amount) AS total_amount
               FROM expenses WHERE date BETWEEN ? AND ?"""
    parameters = [start_date, end_date]
    if category:
        query += " AND category = ?"
        parameters.append(category)
    query += " GROUP BY category ORDER BY category ASC"

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(query, parameters)
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


@mcp.resource("expense://categories", mime_type="application/json")
def categories():
    """Return the current category definitions."""
    return CATEGORIES_PATH.read_text(encoding="utf-8")


def main() -> None:
    """Initialize storage and run the MCP server over stdio."""
    init_db()
    mcp.run()
