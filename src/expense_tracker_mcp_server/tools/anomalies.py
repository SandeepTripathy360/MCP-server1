
import sqlite3
import statistics

from ..server import mcp
from ..server import DB_PATH


@mcp.tool()
def detect_spending_anomalies(
    start_date: str,
    end_date: str,
    threshold: float = 2.0
):
    """Detect unusually high expenses using historical category spending."""

    if threshold <= 0:
        return {
            "status": "error",
            "message": "Threshold must be greater than zero."
        }

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.execute(
            """
            SELECT category, amount
            FROM expenses
            WHERE date < ?
            """,
            (start_date,)
        )

        historical_data = cursor.fetchall()

        cursor = connection.execute(
            """
            SELECT id, date, amount, category, subcategory, note
            FROM expenses
            WHERE date BETWEEN ? AND ?
            """,
            (start_date, end_date)
        )

        current_expenses = cursor.fetchall()

    # Group historical amounts by category
    category_history = {}

    for category, amount in historical_data:
        category_history.setdefault(category, []).append(amount)

    anomalies = []

    for expense in current_expenses:

        expense_id, date, amount, category, subcategory, note = expense

        history = category_history.get(category, [])

        # Need sufficient historical records
        if len(history) < 2:
            continue

        mean_amount = statistics.mean(history)
        std_dev = statistics.stdev(history)

        if std_dev == 0:
            continue

        z_score = (amount - mean_amount) / std_dev

        if z_score >= threshold:
            anomalies.append({
                "expense_id": expense_id,
                "date": date,
                "amount": amount,
                "category": category,
                "subcategory": subcategory,
                "note": note,
                "historical_average": round(mean_amount, 2),
                "z_score": round(z_score, 2),
                "reason": "Expense is significantly higher than historical category spending."
            })

    return {
        "status": "ok",
        "total_anomalies": len(anomalies),
        "anomalies": anomalies
    }
