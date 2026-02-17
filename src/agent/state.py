from typing import TypedDict, List, Any

class AgentState(TypedDict):
    question: str
    schema_context: str
    graph_path: List[str] # From Knowledge Graph
    sql_query: str
    data_result: Any
    error: str
    retries: int
    trace: List[str]      # For UI "Thinking" logs