import json
import pandas as pd
from mcp.server.fastmcp import FastMCP
from sqlalchemy import create_engine, text
from src.config import settings
from src.rag.schema_loader import SchemaLoader
from src.logger import setup_logger

logger = setup_logger("mcp_server")
mcp = FastMCP("NeuroSQL")
engine = create_engine(settings.DB_URI)

@mcp.tool()
def get_schema_json() -> str:
    loader = SchemaLoader()
    return json.dumps(loader.get_schema_metadata())

@mcp.tool()
def execute_sql(query: str) -> str:
    if any(x in query.lower() for x in ["drop", "delete", "insert", "alter"]):
        return "Error: Read-Only Access."
    try:
        df = pd.read_sql(query, engine)
        return df.to_json(orient='records')
    except Exception as e:
        return f"Database Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()