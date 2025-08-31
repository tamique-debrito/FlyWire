import numpy as np
from graph_class import Graph
import networkx as nx

import matplotlib.pyplot as plt
from local_clique_size import load_clique_sizes


def degree_percentiles(graph: Graph, step: int = 5):
    """
    Compute degree percentiles for the graph.
    Returns a dict mapping percentile -> degree value.
    """
    degrees = [len(node.connections) for node in graph.nodes.values()]
    if not degrees:
        return {}
    
    percentiles = range(step, 101, step)
    results = {p: int(np.percentile(degrees, p)) for p in percentiles}
    return results

#print(degree_percentiles(Graph.load_default_graph()))

def clique_size_percentiles(graph: Graph, step: int = 5, max_degree: int = 500):
    """
    For each node with degree < max_degree:
      - find the maximum clique that node is part of
      - record its size
    Then summarize clique sizes by percentiles.
    """
    node_clique_sizes = []

    counter = 0
    one_twentieth = int(len(graph.nodes) / 20)

    for node in graph.nodes.values():
        degree = len(node.connections)
        if counter % one_twentieth == 0:
            print(f"{int(100 * counter / len(graph.nodes))}% done")
        counter += 1
        if degree >= max_degree:
            continue  # skip overly connected nodes

        # Induced subgraph: node + neighbors
        nx_subgraph = nx.Graph()
        all_nodes = [node.node_id] + [n.node_id for n in node.connections]
        nx_subgraph.add_nodes_from(all_nodes)

        for n1 in all_nodes:
            for n2 in graph.nodes[n1].connections:
                if n2.node_id in all_nodes:
                    nx_subgraph.add_edge(n1, n2.node_id)

        # Find cliques in this subgraph that contain the node
        cliques = [
            c for c in nx.find_cliques(nx_subgraph)
            if node.node_id in c
        ]
        if cliques:
            max_clique_size = max(len(c) for c in cliques)
            node_clique_sizes.append((node.node_id, max_clique_size))

    if not node_clique_sizes:
        return {}

    # Extract clique sizes only
    clique_sizes = [size for _, size in node_clique_sizes]

    # Compute percentiles
    percentiles = range(step, 101, step)
    results = {p: int(np.percentile(clique_sizes, p)) for p in percentiles}

    return results

def show_percentiles():
    results = clique_size_percentiles(Graph.load_default_graph(), max_degree=100)
    print(results)

def clique_size_connection_distribution(outlier_threshold=70):
    graph = Graph.load_default_graph()
    clique_sizes = load_clique_sizes()
    nodes = list(graph.nodes.values())
    #nodes = sorted(nodes, key=lambda x: len(x.connections), reverse=True)
    outliers = [n for n in nodes if len(n.connections) >= outlier_threshold]
    non_outliers = [n for n in nodes if len(n.connections) < outlier_threshold]
    show_histogram("regular", clique_sizes, non_outliers)
    show_histogram("outliers", clique_sizes, outliers, clique_size_clip=40)

def show_histogram(extra_title, clique_sizes, non_outliers, clique_size_clip=12):
    connectivities = []
    clique_values = []
    for node in non_outliers:
        node_id = node.node_id
        if node_id not in clique_sizes:
            continue  # skip nodes without a clique size
        connectivities.append(len(node.connections))
        clique_values.append(min(clique_sizes[node_id], clique_size_clip))

    connectivities = np.array(connectivities)
    clique_values = np.array(clique_values)

    # 2D histogram
    plt.figure(figsize=(8, 6))
    plt.hist2d(connectivities, clique_values, bins=(50, clique_size_clip), cmap='viridis')
    plt.colorbar(label='Count')
    plt.xlabel("Node Connectivity (Degree)")
    plt.ylabel("Clique Size")
    plt.title(f"Distribution of Node Connectivity vs Clique Size {extra_title}")
    plt.tight_layout()
    plt.show()
clique_size_connection_distribution()