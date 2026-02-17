from langchain_chroma import Chroma
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from langchain_aws import BedrockEmbeddings
from sentence_transformers import CrossEncoder
from src.config import settings

class HybridRetriever:
    def __init__(self, texts, metadatas=None):
        # 1. Embeddings for Vector Search
        self.embeddings = BedrockEmbeddings(
            region_name=settings.AWS_DEFAULT_REGION,
            model_id="amazon.titan-embed-text-v1" 
        )
        
        # 2. Vector Store
        self.vectorstore = Chroma.from_texts(texts, self.embeddings, metadatas=metadatas)
        self.vec_retriever = self.vectorstore.as_retriever(search_kwargs={"k": 5})
        
        # 3. BM25 (Keyword) Retriever
        self.bm25_retriever = BM25Retriever.from_texts(texts, metadatas=metadatas)
        self.bm25_retriever.k = 5
        
        # 4. Ensemble
        self.ensemble = EnsembleRetriever(
            retrievers=[self.bm25_retriever, self.vec_retriever],
            weights=[0.4, 0.6]
        )
        
        # 5. Cross Encoder (Re-ranker)
        self.reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

    def search(self, query, top_k=3):
        # A. Broad Retrieval
        docs = self.ensemble.invoke(query)
        
        # B. Re-ranking
        pairs = [[query, doc.page_content] for doc in docs]
        scores = self.reranker.predict(pairs)
        
        # Sort and return top_k
        sorted_docs = sorted(zip(scores, docs), key=lambda x: x[0], reverse=True)
        return [doc.page_content for _, doc in sorted_docs[:top_k]]