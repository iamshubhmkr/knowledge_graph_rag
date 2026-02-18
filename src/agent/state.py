from typing import TypedDict, List, Any, Optional

class AgentState(TypedDict):
    question: str
    schema_context: str
    graph_path: List[str]
    sql_query: str
    data_result: Optional[str] # JSON string of results
    error: Optional[str]
    retries: int
    trace: List[str]