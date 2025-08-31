from tqdm import tqdm
import pickle
from typing import List, Dict, Set

from graph_class import Graph, Node

def compute_local_subgraph_density(
    nodes: List[Node],
    radius: int = 1,
    base_filename: str = "node_density_scores",
):
    results: Dict = {}

    for node in tqdm(nodes):
        subgraph_nodes: Set = {node}
        frontier: Set = {node}
        for _ in range(radius):
            new_frontier = set()
            for n in frontier:
                new_frontier.update(n.connections)
            new_frontier -= subgraph_nodes
            subgraph_nodes.update(new_frontier)
            frontier = new_frontier

        N = len(subgraph_nodes)
        if N <= 1:
            results[node.node_id] = 0.0
            continue

        internal_edges = sum(
            1 for n in subgraph_nodes for nbr in n.connections if nbr in subgraph_nodes
        ) // 2

        max_edges = N * (N - 1) / 2
        density_score = internal_edges / max_edges
        results[node.node_id] = density_score

    with open(f"{base_filename}{radius}.pkl", "wb") as f:
        pickle.dump(results, f)

    return results

def load_local_density(radius, base_filename: str = "node_density_scores") -> dict:
    with open(f"{base_filename}{radius}.pkl", "rb") as f:
        density_map = pickle.load(f)
    print(f"loaded local density map for radius={radius}")
    return density_map

if __name__ == "__main__":
    compute_local_subgraph_density(list(Graph.load_default_graph().nodes.values()))