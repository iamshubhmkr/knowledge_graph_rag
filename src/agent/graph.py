import json
import asyncio
from langgraph.graph import StateGraph, END
from src.core.llm_factory import get_llm
from src.core.graph_store import SchemaGraph
from src.rag.vector_store import VectorStoreService
from src.rag.value_store import ValueStore
from src.rag.hybrid_search import HybridRetriever
from src.rag.schema_loader import SchemaLoader
from src.agent.mcp_client import load_mcp_tools
from src.agent.state import AgentState
from src.logger import setup_logger

logger = setup_logger("agent_graph")

async def build_agent_graph():
    llm = get_llm()
    tools = await load_mcp_tools()
    
    # 1. Init Knowledge Graph
    schema_tool = next(t for t in tools if t.name == "get_schema_json")
    schema_meta = json.loads(schema_tool.invoke({}))
    kg = SchemaGraph()
    kg.build_from_schema(schema_meta)
    
    # 2. Init Hybrid RAG
    loader = SchemaLoader()
    docs_txt, metadatas = loader.get_schema_docs()
    
    vs_service = VectorStoreService()
    vectorstore = vs_service.load_vector_store()
    
    hybrid_retriever = HybridRetriever(vectorstore, docs_txt, metadatas)
    
    def retrieve(state):
        q = state['question']
        logs = []
        
        # Step 0: Value Check
        val_store = ValueStore()
        potential_entities = [w for w in q.split() if w[0].isupper()] 
        for entity in potential_entities:
            corrected = val_store.correct_entity(entity)
            if corrected and corrected != entity:
                q = q.replace(entity, corrected)
                logs.append(f"Corrected '{entity}' -> '{corrected}'")
        
        # Step 1: Hybrid Search
        docs = hybrid_retriever.search(q, top_k=3)
        relevant_tables = [d.metadata['table_name'] for d in docs]
        
        # Step 2: Pathfinding
        path = []
        if len(relevant_tables) >= 2:
            path = kg.get_shortest_join_path(relevant_tables[0], relevant_tables[-1])
            
        return {"question": q, "schema_context": str(docs), "graph_path": path, "trace": logs + [f"Path: {path}"]}

    def generate(state):
        prompt = f"""You are a SQL Expert.
        Schema: {state['schema_context']}
        Join Path: {state['graph_path']}
        Question: {state['question']}
        Return ONLY valid SQL."""
        res = llm.invoke(prompt)
        sql = res.content.strip().replace("```sql", "").replace("```", "")
        return {"sql_query": sql, "trace": ["Generated SQL"]}

    def execute(state):
        tool = next(t for t in tools if t.name == "execute_sql")
        res = tool.invoke({"query": state['sql_query']})
        if "Error" in res: return {"error": res, "trace": [f"Failed: {res}"]}
        return {"data_result": res, "error": None, "trace": ["Executed SQL"]}

    def reflect(state):
        prompt = f"Fix this SQL error: {state['error']}\nQuery: {state['sql_query']}"
        res = llm.invoke(prompt)
        sql = res.content.strip().replace("```sql", "").replace("```", "")
        return {"sql_query": sql, "retries": state['retries']+1, "trace": ["Self-Corrected"]}

    workflow = StateGraph(AgentState)
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("generate", generate)
    workflow.add_node("execute", execute)
    workflow.add_node("reflect", reflect)
    
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", "execute")
    
    def check(state): return "reflect" if state['error'] and state['retries'] < 3 else END
    workflow.add_conditional_edges("execute", check)
    workflow.add_edge("reflect", "execute")
    
    return workflow.compile()