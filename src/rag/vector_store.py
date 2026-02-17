import os
import shutil
from langchain_chroma import Chroma
from langchain_aws import BedrockEmbeddings
from src.config import settings
from src.logger import setup_logger

logger = setup_logger(__name__)

class VectorStoreService:
    def __init__(self, collection_name="neurosql_schema"):
        self.persist_dir = "chroma_db"
        self.collection_name = collection_name
        
        # specific embedding model for AWS
        self.embeddings = BedrockEmbeddings(
            client=None, # Langchain will create client using env vars
            region_name=settings.AWS_DEFAULT_REGION,
            model_id="amazon.titan-embed-text-v1"
        )

    def create_vector_store(self, texts, metadatas=None):
        """
        Ingests text documents into ChromaDB.
        WARNING: This resets the existing DB for this demo.
        """
        if os.path.exists(self.persist_dir):
            logger.info(f"Clearing existing vector store at {self.persist_dir}")
            shutil.rmtree(self.persist_dir)
            
        logger.info(f"Creating Vector Store with {len(texts)} documents...")
        vectorstore = Chroma.from_texts(
            texts=texts,
            embedding=self.embeddings,
            metadatas=metadatas,
            persist_directory=self.persist_dir,
            collection_name=self.collection_name
        )
        return vectorstore

    def load_vector_store(self):
        """Loads the existing vector store from disk."""
        if not os.path.exists(self.persist_dir):
            raise FileNotFoundError("Vector Store not found. Run ingestion first.")
            
        return Chroma(
            persist_directory=self.persist_dir, 
            embedding_function=self.embeddings,
            collection_name=self.collection_name
        )