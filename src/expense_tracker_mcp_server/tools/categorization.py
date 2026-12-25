
import json

from ..server import mcp
from ..server import CATEGORIES_PATH


@mcp.tool()
def get_categories():
    """Return all available expense categories and subcategories."""

    try:
        with open(CATEGORIES_PATH, "r", encoding="utf-8") as file:
            categories = json.load(file)

        return {
            "status": "ok",
            "categories": categories
        }

    except FileNotFoundError:
        return {
            "status": "error",
            "message": "Categories file not found."
        }

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": "Categories file contains invalid JSON."
        }
