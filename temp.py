import pickle
import networkx as nx

from graph_class import Graph

def max_clique_top_n(graph: Graph, N: int):
    """
    Find the maximum clique among the top N nodes of the graph
    (ranked by number of connections).
    Returns the list of node IDs in the largest clique.
    """
    # Step 1: rank nodes by degree
    sorted_nodes = sorted(
        graph.nodes.values(),
        key=lambda node: len(node.connections),
        reverse=True
    )
    top_nodes = [node.node_id for node in sorted_nodes[:N]]

    # Step 2: build a NetworkX graph from these nodes
    nx_graph = nx.Graph()
    for node in top_nodes:
        nx_graph.add_node(node)

    for node in top_nodes:
        for neighbor in graph.nodes[node].connections:
            if neighbor.node_id in top_nodes:
                nx_graph.add_edge(node, neighbor.node_id)

    # Step 3: find cliques
    cliques = list(nx.find_cliques(nx_graph))
    if not cliques:
        return []

    # Step 4: return the largest clique
    max_clique = max(cliques, key=len)
    return max_clique

graph = Graph.load_default_graph()
print("finding cliques")
for n in [5000]:
    clique = max_clique_top_n(graph, n)
    print(f"Max is {len(clique)} for n={n}")
    print(clique)
    with open(f"i=0 list.pkl", "wb") as f:
        pickle.dump(list(clique), f)

# Max is 3 for n=10
# Max is 4 for n=20
# Max is 7 for n=50
# Max is 8 for n=100
# Max is 8 for n=200
# Max is 11 for n=500
# Max is 14 for n=1000
# Max is 22 for n=2000
# Max is 40 for n=5000 <- This already exceeds the benchmark top clique
