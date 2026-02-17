from mcp.server.fastmcp import FastMCP
from sqlalchemy import create_engine, text
from src.config import settings
import pandas as pd
import json

# Initialize MCP Server
mcp = FastMCP("NeuroSQL_DB_Service")
engine = create_engine(settings.DB_URI)

# Seed DB for Demo purposes
def seed_db():
    with engine.connect() as conn:
        conn.execute(text("CREATE TABLE IF NOT EXISTS users (id INT, name TEXT, email TEXT)"))
        conn.execute(text("CREATE TABLE IF NOT EXISTS orders (id INT, user_id INT, amount FLOAT)"))
        conn.execute(text("INSERT OR IGNORE INTO users VALUES (1, 'Alice', 'alice@corp.com')"))
        conn.execute(text("INSERT OR IGNORE INTO orders VALUES (100, 1, 500.00)"))
        conn.commit()

seed_db()

@mcp.tool()
def get_schema_metadata() -> str:
    """Returns the database schema for the Agent."""
    return json.dumps([
        {"table_name": "users", "columns": ["id", "name", "email"], "foreign_keys": []},
        {"table_name": "orders", "columns": ["id", "user_id", "amount"], "foreign_keys": [{"from": "orders.user_id", "to": "users.id"}]}
    ])

@mcp.tool()
def execute_sql_query(query: str) -> str:
    """Executes a Read-Only SQL query."""
    if "drop" in query.lower() or "delete" in query.lower():
        return "Error: Read-Only Access."
    try:
        df = pd.read_sql(query, engine)
        return df.to_json(orient='records')
    except Exception as e:
        return f"Database Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()