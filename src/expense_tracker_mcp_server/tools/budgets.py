import sqlite3
import datetime
from datetime import date
from ..server import DB_PATH, mcp

@mcp.tool()
def set_monthly_budget(
    month: str,
    category: str,
    budget_amount: float,
    subcategory: str = ""
):
    """Set or update a monthly category or subcategory budget."""

    if budget_amount <= 0:
        return {
            "status": "error",
            "message": "Budget must be greater than zero."
        }

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            INSERT INTO budgets
            (month, category, subcategory, budget_amount)
            VALUES (?, ?, ?, ?)

            ON CONFLICT(month, category, subcategory)
            DO UPDATE SET budget_amount = excluded.budget_amount
            """,
            (month, category, subcategory, budget_amount)
        )

        return {
            "status": "ok",
            "message": "Budget saved successfully.",
            "month": month,
            "category": category,
            "subcategory": subcategory,
            "budget_amount": budget_amount
        }
    
@mcp.tool()
def get_budget_status(
    month: str,
    category: str,
    subcategory: str = ""
):
    """Get monthly budget utilization and remaining amount."""

    try:
        year, month_number = map(int, month.split("-"))

        first_day = date(year, month_number, 1)

        if month_number == 12:
            next_month = date(year + 1, 1, 1)
        else:
            next_month = date(year, month_number + 1, 1)

    except ValueError:
        return {
            "status": "error",
            "message": "Invalid month. Use YYYY-MM format."
        }

    with sqlite3.connect(DB_PATH) as connection:

        # Retrieve the budget
        cursor = connection.execute(
            """
            SELECT budget_amount
            FROM budgets
            WHERE month = ?
            AND category = ?
            AND subcategory = ?
            """,
            (month, category, subcategory)
        )

        result = cursor.fetchone()

        if result is None:
            return {
                "status": "error",
                "message": "No budget found for this category."
            }

        budget_amount = result[0]

        # Calculate total expenses
        cursor = connection.execute(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
            WHERE date >= ?
            AND date < ?
            AND category = ?
            AND subcategory = ?
            """,
            (
                first_day.isoformat(),
                next_month.isoformat(),
                category,
                subcategory
            )
        )

        spent_amount = cursor.fetchone()[0]

        remaining = budget_amount - spent_amount

        utilization = (spent_amount / budget_amount) * 100

        return {
            "status": "ok",
            "month": month,
            "category": category,
            "subcategory": subcategory,
            "budget": budget_amount,
            "spent": spent_amount,
            "remaining": remaining,
            "utilization_percentage": round(utilization, 2),
            "budget_exceeded": spent_amount > budget_amount
        }
@mcp.tool()
def delete_budget(month: str, category: str, subcategory: str = ""):
    """Delete a monthly budget for a category or subcategory."""

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            DELETE FROM budgets
            WHERE month = ? AND category = ? AND subcategory = ?
            """,
            (month, category, subcategory)
        )

        if cursor.rowcount == 0:
            return {
                "status": "error",
                "message": "No matching budget found."
            }

        return {
            "status": "ok",
            "message": f"Budget for {category}/{subcategory} in {month} deleted successfully."
        }
@mcp.tool()
def list_budgets(month: str):
    """List all budgets for a given month."""

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            SELECT id, month, category, subcategory, budget_amount
            FROM budgets
            WHERE month = ?
            ORDER BY category ASC, subcategory ASC
            """,
            (month,)
        )

        columns = [description[0] for description in cursor.description]

        rows = cursor.fetchall()

        return [dict(zip(columns, row)) for row in rows]