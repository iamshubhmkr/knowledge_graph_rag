class NeuroSQLException(Exception):
    """Base exception for the application"""
    pass

class RetrievalError(NeuroSQLException):
    """Raised when RAG/Graph retrieval fails"""
    pass

class ExecutionError(NeuroSQLException):
    """Raised when SQL execution fails"""
    pass