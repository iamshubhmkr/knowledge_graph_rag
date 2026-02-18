from sqlalchemy import create_engine, inspect
from src.config import settings
from src.logger import setup_logger

logger = setup_logger(__name__)

class SchemaLoader:
    def __init__(self):
        self.engine = create_engine(settings.DB_URI)
        self.inspector = inspect(self.engine)

    def get_schema_metadata(self):
        logger.info("Introspecting Database Schema...")
        metadata = []
        for table in self.inspector.get_table_names():
            cols = [c['name'] for c in self.inspector.get_columns(table)]
            fks = [{"from": f"{table}.{fk['constrained_columns'][0]}", "to": f"{fk['referred_table']}.{fk['referred_columns'][0]}"} for fk in self.inspector.get_foreign_keys(table)]
            metadata.append({"table_name": table, "columns": cols, "foreign_keys": fks})
        return metadata

    def get_schema_docs(self):
        meta = self.get_schema_metadata()
        docs = [f"Table: {m['table_name']}\nColumns: {', '.join(m['columns'])}" for m in meta]
        metadatas = [{"table_name": m['table_name']} for m in meta]
        return docs, metadatas