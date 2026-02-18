from langchain_chroma import Chroma
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from sentence_transformers import CrossEncoder
from src.logger import setup_logger

logger = setup_logger(__name__)

class HybridRetriever:
    def __init__(self, vectorstore, texts, metadatas=None):
        self.texts = texts
        self.metadatas = metadatas
        
        # 1. Vector Retriever
        self.vec_retriever = vectorstore.as_retriever(search_kwargs={"k": 10})
        
        # 2. BM25 Retriever
        self.bm25_retriever = BM25Retriever.from_texts(texts, metadatas=metadatas)
        self.bm25_retriever.k = 10
        
        # 3. Ensemble
        self.ensemble = EnsembleRetriever(
            retrievers=[self.bm25_retriever, self.vec_retriever],
            weights=[0.5, 0.5]
        )
        
        # 4. Cross-Encoder
        try:
            self.reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        except Exception as e:
            logger.warning(f"CrossEncoder failed: {e}. Using Ensemble only.")
            self.reranker = None

    def search(self, query, top_k=3):
        # A. Broad Retrieval
        docs = self.ensemble.invoke(query)
        
        if not self.reranker:
            return docs[:top_k]
            
        # B. Re-ranking
        pairs = [[query, doc.page_content] for doc in docs]
        scores = self.reranker.predict(pairs)
        scored_docs = sorted(zip(scores, docs), key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored_docs[:top_k]]