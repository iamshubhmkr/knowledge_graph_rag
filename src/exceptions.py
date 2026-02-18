class NeuroSQLException(Exception):
    pass

class RetrievalError(NeuroSQLException):
    pass

class ExecutionError(NeuroSQLException):
    pass