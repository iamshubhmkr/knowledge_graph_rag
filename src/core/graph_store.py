import networkx as nx
from src.logger import setup_logger

logger = setup_logger(__name__)

class SchemaGraph:
    def __init__(self):
        self.graph = nx.Graph()

    def build_from_schema(self, schema_metadata):
        logger.info(f"Building Knowledge Graph from {len(schema_metadata)} tables.")
        for table in schema_metadata:
            t = table['table_name']
            self.graph.add_node(t, type='table')
            
            for col in table['columns']:
                self.graph.add_edge(t, f"{t}.{col}", relation='contains')
            
            for fk in table.get('foreign_keys', []):
                self.graph.add_edge(fk['from'], fk['to'], relation='foreign_key')

    def get_shortest_join_path(self, start_table, end_table):
        try:
            path = nx.shortest_path(self.graph, source=start_table, target=end_table)
            # Filter to keep only tables in the path
            table_path = [n for n in path if self.graph.nodes[n].get('type') == 'table']
            return table_path
        except Exception:
            return []