import json
from langgraph.graph import StateGraph, END
from src.core.llm_factory import get_llm
from src.core.graph_store import SchemaGraph
from src.agent.mcp_client import load_mcp_tools
from src.agent.prompts import SQL_GEN_PROMPT, REFLECT_PROMPT
from src.agent.state import AgentState

async def build_agent_graph():
    llm = get_llm()
    tools = await load_mcp_tools()
    
    # Initialize Graph (In real app, load this from DB)
    schema_tool = next(t for t in tools if t.name == "get_schema_metadata")
    schema_json = json.loads(schema_tool.invoke({}))
    kg = SchemaGraph()
    kg.build_from_schema(schema_json)

    def retrieve(state):
        # 1. Retrieve Schema (Mocked for brevity, usually Hybrid Search here)
        return {
            "schema_context": str(schema_json), 
            "trace": ["Retrieved Schema Metadata"]
        }

    def plan_path(state):
        # 2. Use Knowledge Graph
        # Simplified: finding path between 'orders' and 'users' based on query keywords
        # In prod, use LLM to extract entities first
        path = kg.get_shortest_join_path("orders", "users")
        return {
            "graph_path": path,
            "trace": [f"Knowledge Graph Path: {path}"]
        }

    def generate(state):
        prompt = SQL_GEN_PROMPT.format(
            schema=state['schema_context'], 
            graph_path=state['graph_path'],
            question=state['question']
        )
        response = llm.invoke(prompt)
        return {"sql_query": response.content.strip(), "trace": ["Generated SQL"]}

    def execute(state):
        exec_tool = next(t for t in tools if t.name == "execute_sql_query")
        result = exec_tool.invoke({"query": state['sql_query']})
        
        if "Database Error" in result:
            return {"error": result, "trace": [f"Error: {result}"]}
        return {"data_result": result, "error": None, "trace": ["Execution Successful"]}

    def reflect(state):
        prompt = REFLECT_PROMPT.format(query=state['sql_query'], error=state['error'])
        response = llm.invoke(prompt)
        return {
            "sql_query": response.content.strip(),
            "retries": state['retries'] + 1,
            "trace": ["Self-Corrected SQL"]
        }

    # Workflow
    workflow = StateGraph(AgentState)
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("plan", plan_path)
    workflow.add_node("generate", generate)
    workflow.add_node("execute", execute)
    workflow.add_node("reflect", reflect)

    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "plan")
    workflow.add_edge("plan", "generate")
    workflow.add_edge("generate", "execute")

    def check_error(state):
        if state['error'] and state['retries'] < 3:
            return "reflect"
        return END

    workflow.add_conditional_edges("execute", check_error, {"reflect": "reflect", END: END})
    workflow.add_edge("reflect", "execute")

    return workflow.compile()