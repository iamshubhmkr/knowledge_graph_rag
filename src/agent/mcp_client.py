from langchain_mcp_adapters.client import MultiServerMCPClient

async def load_mcp_tools():
    client = MultiServerMCPClient()
    # Connects to the running server script
    await client.connect_to_server(
        "neurosql_db",
        command="python",
        args=["src/server/db_service.py"]
    )
    return client.get_tools()