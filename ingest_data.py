import os
import shutil
from sqlalchemy import create_engine, text
from src.rag.schema_loader import SchemaLoader
from src.rag.vector_store import VectorStoreService
from src.rag.value_store import ValueStore
from src.config import settings
from src.logger import setup_logger

logger = setup_logger("ingest")

def setup_database():
    """Seeds the SQLite DB with demo data."""
    if os.path.exists("neurosql.db"):
        os.remove("neurosql.db")
        
    logger.info("Connecting to Database...")
    engine = create_engine(settings.DB_URI)
    
    with engine.connect() as conn:
        # Create Tables
        conn.execute(text("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, region TEXT)"))
        conn.execute(text("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, category TEXT, price FLOAT)"))
        conn.execute(text("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, product_id INTEGER, amount FLOAT, date DATE, FOREIGN KEY(user_id) REFERENCES users(id), FOREIGN KEY(product_id) REFERENCES products(id))"))
        
        # Insert Data
        conn.execute(text("INSERT INTO users VALUES (1, 'Alice Corp', 'alice@corp.com', 'NA'), (2, 'Bob Ltd', 'bob@ltd.com', 'EU')"))
        conn.execute(text("INSERT INTO products VALUES (101, 'Giggle-Bot 3000', 'Toys', 50.0), (102, 'iPhone 15 Pro Max', 'Electronics', 1200.0), (103, 'Samsung Galaxy S24', 'Electronics', 1100.0)"))
        conn.execute(text("INSERT INTO orders VALUES (1001, 1, 101, 50.0, '2023-01-01'), (1002, 1, 102, 1200.0, '2023-02-15'), (1003, 2, 103, 1100.0, '2023-03-10')"))
        
        conn.commit()
    logger.info("✅ Database Seeded Successfully.")

def ingest_vectors():
    """Builds Vector Indices."""
    logger.info("Starting Vector Ingestion...")
    
    # 1. Schema Vectors
    loader = SchemaLoader()
    docs, metadatas = loader.get_schema_docs()
    
    vs = VectorStoreService()
    vs.create_vector_store(docs, metadatas)
    logger.info(f"✅ Schema Vectors Built ({len(docs)} tables).")
    
    # 2. Value Vectors (Step 0)
    val_store = ValueStore()
    engine = create_engine(settings.DB_URI)
    val_store.ingest_values(engine)
    logger.info("✅ High Cardinality Values Indexed.")

if __name__ == "__main__":
    setup_database()
    ingest_vectors()