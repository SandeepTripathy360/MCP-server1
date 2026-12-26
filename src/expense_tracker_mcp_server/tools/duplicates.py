import sqlite3

from ..server import DB_PATH, mcp


@mcp.tool()
def detect_duplicate_expenses(
    date: str,
    amount: float,
    category: str,
    subcategory: str = ""
):
    """Check whether a similar expense already exists."""

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            SELECT id, date, amount, category, subcategory, note
            FROM expenses
            WHERE date = ?
            AND amount = ?
            AND category = ?
            AND subcategory = ?
            """,
            (date, amount, category, subcategory)
        )

        columns = [description[0] for description in cursor.description]
        results = cursor.fetchall()

    if results:
        return {
            "status": "duplicate_found",
            "message": "Potential duplicate expense detected.",
            "matching_expenses": [
                dict(zip(columns, row)) for row in results
            ]
        }

    return {
        "status": "ok",
        "message": "No matching expense found."
    }
