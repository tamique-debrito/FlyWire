import networkx as nx
import multiprocessing as mp
import pickle

from graph_class import Graph

def make_induced_subgraph_repr(graph: Graph, node_id: str):
    """
    Build a lightweight representation of the induced subgraph
    for node_id and its neighbors.
    Returns (node_id, nodes, edges).
    """
    node = graph.nodes[node_id]
    all_nodes = [node.node_id] + [n.node_id for n in node.connections]
    edges = []

    for n1 in all_nodes:
        for n2 in graph.nodes[n1].connections:
            if n2.node_id in all_nodes and n1 < n2.node_id:  # avoid duplicates
                edges.append((n1, n2.node_id))

    return (node_id, all_nodes, edges)


def clique_size_from_repr(subgraph_repr) -> tuple[str, int]:
    """
    Given a subgraph representation (node_id, nodes, edges),
    compute the maximum clique size containing node_id.
    """
    node_id, nodes, edges = subgraph_repr
    nx_subgraph = nx.Graph()
    nx_subgraph.add_nodes_from(nodes)
    nx_subgraph.add_edges_from(edges)

    cliques = [c for c in nx.find_cliques(nx_subgraph) if node_id in c]
    max_clique_size = max((len(c) for c in cliques), default=1)

    return node_id, max_clique_size


def process_batch(subgraph_reprs: list[tuple]) -> dict:
    """
    Process a batch of subgraph representations.
    """
    print("starting batch")
    results = {nid: size for nid, size in map(clique_size_from_repr, subgraph_reprs)}
    print("batch complete")
    return results


def batch_nodes_by_degree(graph: Graph, threshold: int) -> list[list[str]]:
    """
    Group nodes into batches such that the sum of their degrees
    does not exceed threshold per batch.
    """
    nodes_and_degrees = [(nid, len(node.connections)) for nid, node in graph.nodes.items()]
    nodes_and_degrees.sort(key=lambda x: x[1])

    batches = []
    current_batch, current_sum = [], 0

    for nid, degree in nodes_and_degrees:
        if current_sum + degree > threshold and current_batch:
            batches.append(current_batch)
            current_batch, current_sum = [], 0
        current_batch.append(nid)
        current_sum += degree

    if current_batch:
        batches.append(current_batch)

    return batches


def compute_all_clique_sizes(graph: Graph, workers: int = 4, threshold: int = 2000,
                             out_file: str = "clique_sizes.pkl") -> dict:
    """
    Compute maximum clique size for every node using multiprocessing with batched nodes.
    Each batch is pre-transformed into a picklable subgraph representation.
    """
    print("preprocessing")
    batches = batch_nodes_by_degree(graph, threshold)
    print(f"Got {len(batches)} batches overall")

    # Pre-build representations to avoid pickling Graph
    subgraph_batches = []
    for batch in batches:
        subgraph_batches.append([make_induced_subgraph_repr(graph, nid) for nid in batch])
    print(f"Mapped to representations")
    # Parallel processing
    with mp.Pool(processes=workers) as pool:
        results = pool.map(process_batch, subgraph_batches)

    clique_map = {}
    for d in results:
        clique_map.update(d)

    with open(out_file, "wb") as f:
        pickle.dump(clique_map, f)

    return clique_map


def load_clique_sizes(filename: str= "clique_sizes.pkl") -> dict:
    """Load the pickled node_id -> clique_size map."""
    with open(filename, "rb") as f:
        size_map = pickle.load(f)
    print("loaded local clique size map")
    return size_map

if __name__ == "__main__":
    #compute_all_clique_sizes(Graph.load_default_graph())
    sizes = load_clique_sizes()