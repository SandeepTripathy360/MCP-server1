"""Shared MCP server instance and project paths."""

from pathlib import Path

from fastmcp import FastMCP

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "expenses.db"

mcp = FastMCP("PersonalFinance")
