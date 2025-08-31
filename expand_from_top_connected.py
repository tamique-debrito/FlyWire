import pickle
from typing import List, Tuple, Set

from matplotlib import pyplot as plt
from tqdm import tqdm

from graph_class import Graph, Node
from local_clique_size import load_clique_sizes

def build_set_and_track_density(
    nodes: List[Node],
    top_k_filter: int = 0,
    checkpoint_fn = None,
    stop_at = None
):
    sorted_nodes = sorted(nodes, key=lambda n: len(n.connections), reverse=True)
    if top_k_filter > 0:
        sorted_nodes = sorted_nodes[top_k_filter:]

    node_set: Set = set()
    density_track: List[Tuple[int, float]] = []

    total_edges = 0
    node_set_size_last_checkpoint = 0

    for node in tqdm(sorted_nodes):
        if node in node_set:
            continue

        new_nodes = {node, *node.connections}
        new_nodes -= node_set
        node_set.update(new_nodes)

        if stop_at is not None and len(node_set) >= stop_at:
            return density_track, [n.node_id for n in node_set]

        # Periodically track of density as nodes are added
        if checkpoint_fn and checkpoint_fn(len(node_set), node_set_size_last_checkpoint):
            total_edges = sum(1 for node in node_set for n in node.connections if n in node_set) // 2
            N = len(node_set)
            max_edges = N * (N - 1) / 2 if N > 1 else 1
            density = total_edges / max_edges
            density_track.append((N, density))
            node_set_size_last_checkpoint = N

    if len(density_track) == 0 or density_track[-1][0] != len(node_set):
        N = len(node_set)
        max_edges = N * (N - 1) / 2 if N > 1 else 1
        density = total_edges / max_edges
        density_track.append((N, density))

    return density_track, [n.node_id for n in node_set]


def get_density_at_index(nodes, idx, exclude_top_k = 0):
    if idx == 0 or idx == 1:
        return 1
    node_set = set(nodes[exclude_top_k:idx])
    total_edges = sum(1 for node in node_set for n in node.connections if n in node_set) // 2
    N = len(node_set)
    max_edges = N * (N - 1) / 2 if N > 1 else 1
    density = total_edges / max_edges
    return density

def simple_expand_from_top(
    nodes: List[Node],
    breakpoints = None,
    stop_at = None,
):
    sorted_nodes = sorted(nodes, key=lambda n: len(n.connections), reverse=True)
    if breakpoints is None:
        one_tenth = len(sorted_nodes) // 10
        breakpoints = [one_tenth * i for i in range(10)]
    
    node_set: Set = set()
    density_track: List[Tuple[int, float]] = []

    total_edges = 0

    for breakpoint in tqdm(breakpoints):
        node_set = set(sorted_nodes[:breakpoint])
        if stop_at is not None and len(node_set) >= stop_at:
            return density_track, [n.node_id for n in node_set]

        total_edges = sum(1 for node in node_set for n in node.connections if n in node_set) // 2
        N = len(node_set)
        max_edges = N * (N - 1) / 2 if N > 1 else 1
        density = total_edges / max_edges
        density_track.append((N, density))

    if len(density_track) == 0 or density_track[-1][0] != len(node_set):
        N = len(node_set)
        max_edges = N * (N - 1) / 2 if N > 1 else 1
        density = total_edges / max_edges
        density_track.append((N, density))

    return density_track, [n.node_id for n in node_set]

from typing import Callable, List

def find_largest_inputs_for_thresholds(
    f: Callable[[int], float],
    N: int,
    thresholds: List[float],
):
    indexed_thresholds = sorted(enumerate(thresholds), key=lambda x: x[1], reverse=True)

    results: list[None | int] = [None] * len(thresholds)
    left_bound = 0

    for idx, t in indexed_thresholds:
        print(f"Running for threshold {t}")
        low, high = left_bound, N - 1
        best = -1

        while low <= high:
            mid = (low + high) // 2
            val = f(mid)
            if val >= t:
                best = mid
                low = mid + 1
            else:
                high = mid - 1

        results[idx] = best
        if best != -1:
            left_bound = best

    return results

def track_density_and_display():
    def checkpoint_fn(num_nodes, last_checkpoint_size):
        return abs(num_nodes - last_checkpoint_size) > 5000
    #density, node_set = build_set_and_track_density(list(Graph.load_default_graph().nodes.values()), top_k_filter=500, checkpoint_fn=checkpoint_fn)
    density, node_set = simple_expand_from_top(
        list(Graph.load_default_graph().nodes.values()),
        breakpoints=[
            18826 + i for i in range(3)
        ] + [
            34344 + i for i in range(2)
        ] + [
            73000 + 1000 * i for i in range(4)
        ]
    )
    # with open(f"i=10 list.pkl", "wb") as f:
    #     pickle.dump(node_set, f)
    x, y = [d[0] for d in density], [d[1] for d in density]
    plt.plot(x, y, marker="o")
    plt.xlabel("Number of nodes added")
    plt.ylabel("Density")
    plt.title("Density vs number of nodes added (expanding from top-connected)")
    plt.show()

#track_density_and_display()

def find_best_indices():
    thresholds = [1 / 2 ** i for i in range(12)]
    clique_size = load_clique_sizes()
    sorted_nodes = sorted(Graph.load_default_graph().nodes.values(), key=lambda n: len(n.connections), reverse=True)
    #sorted_nodes = sorted(Graph.load_default_graph().nodes.values(), key=lambda n: clique_size[n.node_id] + len(n.connections), reverse=True)
    exclude_top_k = 40
    def density_fn(idx):
        density = get_density_at_index(sorted_nodes, idx, exclude_top_k=exclude_top_k)
        return density
    # Note that the search function assumes that the input function is monotonic, but technically density_fn isn't monotonic. It is close enough for larger input values, however
    results = find_largest_inputs_for_thresholds(density_fn, len(sorted_nodes) - exclude_top_k, thresholds)
    print(results)

find_best_indices()