"""Application entry point and shared FastMCP instance."""

import sqlite3

from .server import CATEGORIES_PATH, DB_PATH, mcp
from .tools import anomalies as _anomalies
from .tools import analytics as _analytics
from .tools import budgets as _budgets
from .tools import categorization as _categorization
from .tools import duplicates as _duplicates
from .tools import expenses as _expenses
from .tools import insights as _insights


@mcp.resource("expense://categories", mime_type="application/json")
def categories() -> str:
    """Return the current category definitions."""
    return CATEGORIES_PATH.read_text(encoding="utf-8")


def init_db() -> None:
    """Create the database tables used by the tools."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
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


if __name__ == "__main__":
    main()
