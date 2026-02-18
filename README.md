🚀 NeuroSQL: Execution Guide & Architecture Flow

PrerequisitesEnsure you have your AWS Credentials ready (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY) with access to Bedrock (Claude 3.5 Sonnet) and Titan Embeddings.Sequence of OperationStep 1: Environment SetupScript Used: .env, pyproject.toml
Create a .env file in the root directory.
Install dependencies:Bashpip install .

What happens: This installs langchain, streamlit, mcp, and sqlalchemy. It registers the src package so python can find your modules.Step 2: The "Big Bang" (Ingestion & Seeding)Script Used: ingest_data.pyCommand:Bashpython ingest_data.py

What is happening here?This script initializes the "Brain" and "Memory" of the application. It runs once to prepare the system.Database Creation (setup_database):Connects to SQLite via sqlalchemy.Creates tables (users, products, orders) and inserts dummy data.

Result: A file neurosql.db is created.Schema Indexing (SchemaLoader + VectorStoreService):Introspection: src/rag/schema_loader.py scans the new database to find table names, columns, and foreign keys.Vectorization: Sends table descriptions to AWS Bedrock (Titan) to create embeddings.Storage: Saves these vectors into chroma_schema/ folder.

Why: This allows Node 1 (Retriever) to find the right tables later.High Cardinality Indexing (ValueStore):

Step 0 Prep: src/rag/value_store.py extracts unique values from high-cardinality columns (like Product Name).Vectorization: Embeds specific values like "Giggle-Bot 3000".Storage: Saves these into chroma_values/ folder.Why: This allows the Agent to fix spelling mistakes (e.g., "GiggleBot" -> "Giggle-Bot 3000") before writing SQL.

Step 3: Launching the ApplicationScript Used: ui/app.pyCommand:Bashstreamlit run ui/app.py
What is happening here?This single command launches the entire Client-Server Architecture.Frontend Initialization: Streamlit spins up the web server on Port 8501.

Agent Initialization (build_agent_graph in src/agent/graph.py):The Knowledge Graph (src/core/graph_store.py) is built in-memory by reading the neurosql.db schema.The Vector Stores (chroma_schema and chroma_values) are loaded from disk.MCP Server Auto-Spawn (src/agent/mcp_client.py):Crucial Detail: You do NOT need to run the MCP server manually.The Agent client automatically spawns a subprocess running python src/server/db_service.py.This establishes a secure communication channel between the Agent (Brain) and the DB Service (Tools).

Step 4: The Runtime Flow (User Asks a Question)Scripts Involved: src/agent/graph.py -> src/server/db_service.pyWhen you type "Who bought the GiggleBot?" in the UI, this pipeline triggers:Node: Retrieve (src/agent/graph.py)

Step 0 (Value Check): Calls ValueStore. Maps "GiggleBot" $\rightarrow$ "Giggle-Bot 3000".Step 1 (Hybrid Search): Queries chroma_schema to find Products, Orders, Users tables.

Step 2 (Graph Pathfinding): Uses NetworkX to find the shortest JOIN path: Products -> Orders -> Users.Node: Generate (src/agent/graph.py)Sends the Schema + Graph Path + Question to AWS Bedrock (Claude).Bedrock writes the SQL query.Node: Execute (src/server/db_service.py)The Agent sends the SQL to the MCP Server via the secure tool protocol.

Safety Check: The MCP Server validates there are no DROP statements.Execution: The Server runs the SQL on neurosql.db and returns JSON data.Node: Reflect (Optional)If Execution fails, the Agent loops to the Reflect Node, asks Bedrock to fix the SQL error, and retries.Final Output (ui/app.py)

Streamlit receives the JSON data and renders it as a Pandas DataFrame.

3. Summary Checklist for DeploymentIf you are deploying this to AWS ECS or a VM, ensure:[ ] Env Vars: .env variables are set in the cloud environment.[ ] 

Ingest First: You must run python ingest_data.py as part of the build process (or before the container starts) to ensure the local vector DBs (chroma_values, chroma_schema) exist.[ ] Ports: Expose Port 8501 for Streamlit.





## Prerequisites
Ensure you have your AWS Credentials ready (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`) with access to **Bedrock (Claude 3.5 Sonnet)** and **Titan Embeddings**.

---

## Sequence of Operation

### Step 1: Environment Setup
**Script Used:** `.env`, `pyproject.toml`

1.  Create a `.env` file in the root directory.
2.  Install dependencies:
    ```bash
    pip install .
    ```
    * **What happens:** This installs `langchain`, `streamlit`, `mcp`, and `sqlalchemy`. It registers the `src` package so python can find your modules.

### Step 2: The "Big Bang" (Ingestion & Seeding)
**Script Used:** `ingest_data.py`

**Command:**
```bash
python ingest_data.py


What is happening here?
This script initializes the "Brain" and "Memory" of the application. It runs once to prepare the system.
1. Database Creation (setup_database):
    * Connects to SQLite via sqlalchemy.
    * Creates tables (users, products, orders) and inserts dummy data.
    * Result: A file neurosql.db is created.
2. Schema Indexing (SchemaLoader + VectorStoreService):
    * Introspection: src/rag/schema_loader.py scans the new database to find table names, columns, and foreign keys.
    * Vectorization: Sends table descriptions to AWS Bedrock (Titan) to create embeddings.
    * Storage: Saves these vectors into chroma_schema/ folder.
    * Why: This allows Node 1 (Retriever) to find the right tables later.
3. High Cardinality Indexing (ValueStore):
    * Step 0 Prep: src/rag/value_store.py extracts unique values from high-cardinality columns (like Product Name).
    * Vectorization: Embeds specific values like "Giggle-Bot 3000".
    * Storage: Saves these into chroma_values/ folder.
    * Why: This allows the Agent to fix spelling mistakes (e.g., "GiggleBot" -> "Giggle-Bot 3000") before writing SQL.
Step 3: Launching the Application
Script Used: ui/app.py
Command:
Bash

streamlit run ui/app.py
What is happening here?
This single command launches the entire Client-Server Architecture.
1. Frontend Initialization: Streamlit spins up the web server on Port 8501.
2. Agent Initialization (build_agent_graph in src/agent/graph.py):
    * The Knowledge Graph (src/core/graph_store.py) is built in-memory by reading the neurosql.db schema.
    * The Vector Stores (chroma_schema and chroma_values) are loaded from disk.
3. MCP Server Auto-Spawn (src/agent/mcp_client.py):
    * Crucial Detail: You do NOT need to run the MCP server manually.
    * The Agent client automatically spawns a subprocess running python src/server/db_service.py.
    * This establishes a secure communication channel between the Agent (Brain) and the DB Service (Tools).
Step 4: The Runtime Flow (User Asks a Question)
Scripts Involved: src/agent/graph.py -> src/server/db_service.py
When you type "Who bought the GiggleBot?" in the UI, this pipeline triggers:
1. Node: Retrieve (src/agent/graph.py)
    * Step 0 (Value Check): Calls ValueStore. Maps "GiggleBot" $\rightarrow$ "Giggle-Bot 3000".
    * Step 1 (Hybrid Search): Queries chroma_schema to find Products, Orders, Users tables.
    * Step 2 (Graph Pathfinding): Uses NetworkX to find the shortest JOIN path: Products -> Orders -> Users.
2. Node: Generate (src/agent/graph.py)
    * Sends the Schema + Graph Path + Question to AWS Bedrock (Claude).
    * Bedrock writes the SQL query.
3. Node: Execute (src/server/db_service.py)
    * The Agent sends the SQL to the MCP Server via the secure tool protocol.
    * Safety Check: The MCP Server validates there are no DROP statements.
    * Execution: The Server runs the SQL on neurosql.db and returns JSON data.
4. Node: Reflect (Optional)
    * If Execution fails, the Agent loops to the Reflect Node, asks Bedrock to fix the SQL error, and retries.
5. Final Output (ui/app.py)
    * Streamlit receives the JSON data and renders it as a Pandas DataFrame.

Summary Checklist for Deployment
If you are deploying this to AWS ECS or a VM, ensure:
* [ ] Env Vars: .env variables are set in the cloud environment.
* [ ] Ingest First: You must run python ingest_data.py as part of the build process (or before the container starts) to ensure the local vector DBs (chroma_values, chroma_schema) exist.
* [ ] Ports: Expose Port 8501 for Streamlit.
