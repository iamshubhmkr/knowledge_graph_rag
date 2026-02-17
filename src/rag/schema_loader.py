import json
from sqlalchemy import create_engine, inspect
from src.config import settings
from src.logger import setup_logger

logger = setup_logger(__name__)

class SchemaLoader:
    def __init__(self, db_uri=settings.DB_URI):
        self.engine = create_engine(db_uri)
        self.inspector = inspect(self.engine)

    def get_schema_metadata(self):
        """
        Introspects the DB and returns structured metadata for the Graph.
        Returns: List[Dict]
        """
        metadata = []
        table_names = self.inspector.get_table_names()
        
        for table in table_names:
            # Get Columns
            columns = [col['name'] for col in self.inspector.get_columns(table)]
            
            # Get Foreign Keys
            fks = []
            for fk in self.inspector.get_foreign_keys(table):
                # Format: orders.user_id -> users.id
                fks.append({
                    "from": f"{table}.{fk['constrained_columns'][0]}",
                    "to": f"{fk['referred_table']}.{fk['referred_columns'][0]}"
                })
                
            metadata.append({
                "table_name": table,
                "columns": columns,
                "foreign_keys": fks
            })
            
        return metadata

    def get_schema_docs(self):
        """
        Converts schema into text documents for RAG retrieval.
        Returns: List[str] (page_content), List[Dict] (metadata)
        """
        schema = self.get_schema_metadata()
        docs = []
        metadatas = []
        
        for table in schema:
            # Create a rich description for the LLM
            # In a real app, you might use an LLM here to generate a summary
            doc_text = f"Table: {table['table_name']}\nColumns: {', '.join(table['columns'])}"
            
            docs.append(doc_text)
            metadatas.append({"table_name": table['table_name']})
            
        return docs, metadatas

# Utility to run standalone for testing
if __name__ == "__main__":
    loader = SchemaLoader()
    print(json.dumps(loader.get_schema_metadata(), indent=2))