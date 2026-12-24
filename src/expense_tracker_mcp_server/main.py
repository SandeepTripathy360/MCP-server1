"""Application entry point and shared FastMCP instance."""

import sqlite3
from pathlib import Path

from .server import DB_PATH, mcp
from .tools import budgets as _budgets
from .tools import expenses as _expenses
from .tools import insights as _insights

CATEGORIES_PATH = Path(__file__).resolve().parent / "resources" / "categories.json"


@mcp.resource("expense://categories", mime_type="application/json")
def categories() -> str:
    """Return the current category definitions."""
    return CATEGORIES_PATH.read_text(encoding="utf-8")


def init_db() -> None:
    """Create the database tables used by the tools."""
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
        connection.execute(
            """CREATE TABLE IF NOT EXISTS budgets(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT NOT NULL DEFAULT '',
                budget_amount REAL NOT NULL,
                UNIQUE(month, category, subcategory)
            )"""
        )


def main() -> None:
    """Initialize storage and run the MCP server over stdio."""
    init_db()
    mcp.run()
