import os
import shutil
from sqlalchemy import text
from langchain_chroma import Chroma
from langchain_aws import BedrockEmbeddings
from src.config import settings
from src.logger import setup_logger

logger = setup_logger(__name__)

class ValueStore:
    def __init__(self):
        self.persist_dir = "chroma_values"
        self.embeddings = BedrockEmbeddings(region_name=settings.AWS_DEFAULT_REGION, model_id="amazon.titan-embed-text-v1")

    def ingest_values(self, engine):
        if os.path.exists(self.persist_dir):
            shutil.rmtree(self.persist_dir)
            
        targets = [("products", "name"), ("users", "name")]
        texts, metadatas = [], []
        
        with engine.connect() as conn:
            for t, c in targets:
                rows = conn.execute(text(f"SELECT DISTINCT {c} FROM {t}")).fetchall()
                for r in rows:
                    texts.append(str(r[0]))
                    metadatas.append({"column": f"{t}.{c}"})
        
        Chroma.from_texts(texts, self.embeddings, metadatas=metadatas, persist_directory=self.persist_dir, collection_name="values")

    def correct_entity(self, query_term):
        try:
            vs = Chroma(persist_directory=self.persist_dir, embedding_function=self.embeddings, collection_name="values")
            res = vs.similarity_search(query_term, k=1)
            return res[0].page_content if res else None
        except Exception:
            return None