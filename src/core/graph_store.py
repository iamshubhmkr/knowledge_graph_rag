import networkx as nx
from src.logger import setup_logger

logger = setup_logger(__name__)

class SchemaGraph:
    def __init__(self):
        self.graph = nx.Graph()

    def build_from_schema(self, schema_metadata):
        """
        Builds graph from schema dict.
        schema_metadata = [{'table': 'users', 'columns': ['id', 'name'], 'foreign_keys': [...]}]
        """
        logger.info("Building Knowledge Graph from Schema...")
        for table in schema_metadata:
            t_name = table['table_name']
            self.graph.add_node(t_name, type='table')
            
            for col in table['columns']:
                col_node = f"{t_name}.{col}"
                self.graph.add_node(col_node, type='column')
                # Edge: Table contains Column
                self.graph.add_edge(t_name, col_node, relation='contains')

            # Edge: Foreign Keys
            for fk in table.get('foreign_keys', []):
                # fk = {'from': 'orders.user_id', 'to': 'users.id'}
                self.graph.add_edge(fk['from'], fk['to'], relation='foreign_key')

    def get_shortest_join_path(self, start_node, end_node):
        try:
            path = nx.shortest_path(self.graph, source=start_node, target=end_node)
            # Filter path to only show Tables to help the LLM
            tables_only = [n for n in path if self.graph.nodes[n].get('type') == 'table']
            return tables_only
        except nx.NetworkXNoPath:
            return None
        except Exception as e:
            logger.error(f"Graph traversal failed: {e}")
            return None