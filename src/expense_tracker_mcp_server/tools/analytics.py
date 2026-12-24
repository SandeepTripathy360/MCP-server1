import sqlite3
import datetime
from datetime import date
from ..server import DB_PATH, mcp

@mcp.tool()
def get_monthly_spending_trend(start_date: str, end_date: str):
    """Get total spending grouped by month within a date range."""

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            SELECT
                SUBSTR(date, 1, 7) AS month,
                SUM(amount) AS total_spent
            FROM expenses
            WHERE date BETWEEN ? AND ?
            GROUP BY SUBSTR(date, 1, 7)
            ORDER BY month ASC
            """,
            (start_date, end_date)
        )

        results = cursor.fetchall()

    return [
        {
            "month": month,
            "total_spent": round(total_spent, 2)
        }
        for month, total_spent in results
    ]
@mcp.tool()
def get_top_expenses(start_date: str, end_date: str, limit: int = 5):
    """Get the highest-value expenses within a date range."""

    if limit <= 0:
        return {
            "status": "error",
            "message": "Limit must be greater than zero."
        }

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            SELECT id, date, amount, category, subcategory, note
            FROM expenses
            WHERE date BETWEEN ? AND ?
            ORDER BY amount DESC
            LIMIT ?
            """,
            (start_date, end_date, limit)
        )

        columns = [description[0] for description in cursor.description]
        results = cursor.fetchall()

    return [dict(zip(columns, row)) for row in results]
@mcp.tool()
def compare_monthly_spending(month1: str, month2: str):
    """Compare total spending between two months."""

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            SELECT
                SUBSTR(date, 1, 7) AS month,
                COALESCE(SUM(amount), 0) AS total_spent
            FROM expenses
            WHERE SUBSTR(date, 1, 7) IN (?, ?)
            GROUP BY SUBSTR(date, 1, 7)
            """,
            (month1, month2)
        )

        results = dict(cursor.fetchall())

    spending1 = results.get(month1, 0)
    spending2 = results.get(month2, 0)

    difference = spending2 - spending1

    if spending1 > 0:
        percentage_change = (difference / spending1) * 100
    else:
        percentage_change = None

    if difference > 0:
        trend = "increased"
    elif difference < 0:
        trend = "decreased"
    else:
        trend = "unchanged"

    return {
        "month1": month1,
        "month1_spending": round(spending1, 2),
        "month2": month2,
        "month2_spending": round(spending2, 2),
        "difference": round(difference, 2),
        "percentage_change": (
            round(percentage_change, 2)
            if percentage_change is not None else None
        ),
        "trend": trend
    }
@mcp.tool()
def get_subcategory_breakdown(
    category: str,
    start_date: str,
    end_date: str
):
    """Get spending distribution across subcategories of a category."""

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            SELECT
                subcategory,
                SUM(amount) AS total_spent
            FROM expenses
            WHERE category = ?
            AND date BETWEEN ? AND ?
            GROUP BY subcategory
            ORDER BY total_spent DESC
            """,
            (category, start_date, end_date)
        )

        results = cursor.fetchall()

    total_spending = sum(row[1] for row in results)

    breakdown = []

    for subcategory, amount in results:
        percentage = (
            (amount / total_spending) * 100
            if total_spending > 0 else 0
        )

        breakdown.append({
            "subcategory": subcategory,
            "total_spent": round(amount, 2),
            "percentage": round(percentage, 2)
        })

    return {
        "category": category,
        "start_date": start_date,
        "end_date": end_date,
        "total_spending": round(total_spending, 2),
        "breakdown": breakdown
    }