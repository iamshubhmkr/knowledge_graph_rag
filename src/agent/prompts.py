SQL_GEN_PROMPT = """
You are a SQL Expert.
Schema: {schema}
Relevant Join Path (Hint): {graph_path}

Task: Write a SQL query for: "{question}"
Rules:
1. Return ONLY raw SQL.
2. Use the exact tables provided.
"""

REFLECT_PROMPT = """
Your previous query failed.
Query: {query}
Error: {error}

Fix the query and return ONLY the valid SQL.
"""