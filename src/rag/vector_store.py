import os
import shutil
from langchain_chroma import Chroma
from langchain_aws import BedrockEmbeddings
from src.config import settings
from src.logger import setup_logger

logger = setup_logger(__name__)

class VectorStoreService:
    def __init__(self):
        self.persist_dir = "chroma_schema"
        self.embeddings = BedrockEmbeddings(region_name=settings.AWS_DEFAULT_REGION, model_id="amazon.titan-embed-text-v1")

    def create_vector_store(self, texts, metadatas):
        if os.path.exists(self.persist_dir):
            shutil.rmtree(self.persist_dir)
        Chroma.from_texts(texts, self.embeddings, metadatas=metadatas, persist_directory=self.persist_dir, collection_name="schema")

    def load_vector_store(self):
        return Chroma(persist_directory=self.persist_dir, embedding_function=self.embeddings, collection_name="schema")