import multiprocessing
import pickle
from time import perf_counter
import matplotlib.pyplot as plt

from graph_class import Graph, Node
from local_clique_size import load_clique_sizes
from typing import Callable
import heapq
from typing import Callable, List, Set

from local_subgraph_density import load_local_density

def expand_node_set(initial_nodes: List, max_iters: int, score_fn: Callable | None, thresholds = None):
    node_set: Set = set(initial_nodes)
    if score_fn is None:
        def default_score_fn(node: Node):
            return sum(1 for n in node.connections if n in default_score_fn.node_set)
        score_fn = default_score_fn
    score_fn.node_set = node_set

    # Compute initial internal connections
    internal_connections = sum(
        1 for node in node_set for n in node.connections if n in node_set
    ) // 2
    connection_counts = [internal_connections]

    candidate_nodes = set()
    for node in node_set:
        candidate_nodes.update(node.connections)
    candidate_nodes -= node_set

    heap = []
    for node in candidate_nodes:
        score = score_fn(node)
        heapq.heappush(heap, (-score, node))

    curr_threshold = None if thresholds is None else thresholds.pop(0)

    threshold_sets = []

    for _ in range(max_iters):
        while heap:
            neg_score, candidate = heapq.heappop(heap)
            if candidate in node_set:
                continue

            new_internal_connections = sum(1 for n in candidate.connections if n in node_set)
            node_set.add(candidate)
            internal_connections += new_internal_connections
            if curr_threshold is not None and internal_connections / (len(node_set) * (len(node_set) - 1) / 2) < curr_threshold:
                threshold_set = node_set.copy()
                threshold_set.remove(candidate)
                threshold_sets.append(threshold_set)
                curr_threshold = None if len(thresholds) == 0 else thresholds.pop(0) # type: ignore - thresholds must not be None if curr_threshold is not None
            connection_counts.append(internal_connections)

            # Update heap with candidate's neighbors
            for n in candidate.connections:
                if n not in node_set:
                    score = score_fn(n)
                    heapq.heappush(heap, (-score, n)) # Since connections into the node set should only go up as more nodes are added, existing node/score pairs that are now stale should actually not be a problem
            break  # only add one node per iteration
        else:
            print("!!!!!!!!!!!!!! QUEUE EMPTY")
            break

    return threshold_sets, connection_counts

def parallelizable_expand_node_set(seed_index, max_iters, alpha = 0.5, scorer = "clique"):
    thresholds = [1 / 2 ** i for i in range(12)]
    print("Running parallel expand")
    graph = Graph.load_default_graph()
    sorted_nodes = sorted(graph.nodes.values(), key=lambda x: len(x.connections), reverse=True)
    score_fn = clique_size_scorer_factory(alpha) if scorer == "clique" else local_density_scorer_factory(alpha)
    threshold_sets, connection_counts = expand_node_set([sorted_nodes[seed_index]], max_iters, score_fn, thresholds=thresholds)
    return [set(n.node_id for n in node_set) for node_set in threshold_sets], connection_counts

def draw_density_markers():
    for i in range(12):
        plt.axhline(y=1 / 2 ** i, color='black', linestyle='--', linewidth=0.5)

def compute_expansion(initial_nodes: list[Node], max_iters: int, score_fn = None):
    """
    Runs the expansion and plots connections vs nodes.
    """
    node_set, connection_counts = expand_node_set(initial_nodes, max_iters, score_fn=score_fn)

    x_vals = list(range(len(connection_counts)))  # number of nodes in set (steps)
    y_vals = connection_counts

    plt.figure(figsize=(6,4))
    # plt.plot(x_vals, y_vals, marker="o", linestyle="-", label="connections")
    plt.plot(x_vals, map_connection_counts(y_vals), marker="x", linestyle="-", label="density")
    plt.xlabel("Number of nodes in set")
    plt.ylabel("Metrics")
    plt.title("Expansion of Node Set")
    draw_density_markers()
    plt.grid(True)
    plt.show()

    return node_set, connection_counts

def map_connection_counts(y_vals):
    return [1 if k == 0 else y / (k * (k + 1) / 2) for k, y in enumerate(y_vals)]

def clique_size_scorer_factory(alpha: float) -> Callable[[Node], float]:
    """
    Creates a node scoring function that combines back connections and local clique size.

    Args:
        alpha: Weighting factor between back connections and local clique size.

    Returns:
        A function that takes a node and returns its score.
    """
    def node_score_clique_size(node: Node) -> float:
        back_connections = sum(1 for n in node.connections if n in node_score_clique_size.node_set)
        return back_connections * (1 - alpha) + LOCAL_CLIQUE_SIZE[node.node_id] * alpha
    return node_score_clique_size


def clique_size_square_scorer_factory(alpha: float) -> Callable[[Node], float]:
    """
    Creates a node scoring function that combines back connections and local clique size.

    Args:
        alpha: Weighting factor between back connections and local clique size.

    Returns:
        A function that takes a node and returns its score.
    """
    def node_score_clique_size(node: Node) -> float:
        back_connections = sum(1 for n in node.connections if n in node_score_clique_size.node_set)
        return back_connections * (1 - alpha) + LOCAL_CLIQUE_SIZE[node.node_id] ** 2 * alpha
    return node_score_clique_size


def local_density_scorer_factory(alpha: float) -> Callable[[Node], float]:
    """
    Creates a node scoring function that combines back connections and local clique size.

    Args:
        alpha: Weighting factor between back connections and local clique size.

    Returns:
        A function that takes a node and returns its score.
    """
    def node_score_local_density(node: Node) -> float:
        back_connections = sum(1 for n in node.connections if n in node_score_local_density.node_set)
        return back_connections * (1 - alpha) + len(node.connections) * LOCAL_DENSITY[node.node_id] * alpha
    return node_score_local_density


def combo_scorer_factory(a1, a2) -> Callable[[Node], float]:
    """
    Creates a node scoring function that combines back connections and local clique size.

    Args:
        alpha: Weighting factor between back connections and local clique size.

    Returns:
        A function that takes a node and returns its score.
    """
    def node_score_local_density(node: Node) -> float:
        back_connections = sum(1 for n in node.connections if n in node_score_local_density.node_set)
        return back_connections + a1 * LOCAL_CLIQUE_SIZE[node.node_id] + a2 * len(node.connections) * LOCAL_DENSITY[node.node_id]
    return node_score_local_density




def compute_multi_expansion_parallel(
    start_nodes: list[int],
    max_iters: int,
    alphas: list[float],
    labels: list[str],
    display = True
):
    """
    Run expansion from each start node and plot all results on one graph,
    using different scoring functions and labels.

    Args:
        start_nodes: List of tuples containing the start node and its connectivity.
        max_iters: Maximum number of iterations for expansion.
        score_fns: List of scoring functions.
        labels: List of labels for the scoring functions.
    """
    if display: plt.figure(figsize=(7,5))


    with multiprocessing.Pool(processes=8) as pool:
        results = pool.starmap(parallelizable_expand_node_set, [(seed_idx, max_iters, alpha) for seed_idx, alpha in zip(start_nodes, alphas)])
    all_densities = [map_connection_counts(result[1]) for result in results]
    for density, label in zip(all_densities, labels):
        print(f"Calculating graph for {label}...")
        x_vals = list(range(len(density)))
        if display: plt.plot(
            x_vals, density,
            marker="o", linestyle="-", label=label)
    if display:
        draw_density_markers()
        plt.xlabel("Number of nodes in set")
        plt.ylabel("Internal connections")
        plt.title("Expansion Comparison from Different Start Nodes")
        plt.legend()
        plt.grid(True)
        plt.show()

    return all_densities

def show_correlation_parallel(
    start_nodes: list[int],
    max_iters: int,
    comparison_indices: list[int]
    ):
    
    with multiprocessing.Pool(processes=8) as pool:
        results = pool.starmap(parallelizable_expand_node_set, [(seed_idx, max_iters) for seed_idx in start_nodes])
    all_densities = [map_connection_counts(result[1]) for result in results]
    y = [d[max_iters - 1] for d in all_densities]
    for comparison_index in comparison_indices:
        x = [d[comparison_index] for d in all_densities]
        plt.scatter(x, y, marker="o", label=f"iterations={comparison_index}")
    plt.xlabel(f"Density after comparison number of iterations")
    plt.ylabel(f"Density after {max_iters} iterations")
    plt.title(f"Density after {max_iters} iterations vs density after comparison iterations")
    plt.legend()
    plt.grid(True)
    plt.show()

LOCAL_CLIQUE_SIZE = load_clique_sizes()
LOCAL_DENSITY = load_local_density(radius=1)

def graph_and_compare_expansions():
    graph = Graph.load_default_graph()
    print("Comparing expansions of multiple nodes over iterations")
    sorted_nodes = sorted(graph.nodes.values(), key=lambda x: len(x.connections), reverse=True)
    base_indices = [333, 8000, 10000]#, 17000, 55000]
    indices = base_indices
    start_nodes = [sorted_nodes[idx] for idx in indices]

    #plot_expansion([sorted_nodes[len(sorted_nodes) // 2]], 100, score_fn = score_fn1)
    alphas = [0.5 for _ in indices]
    labels = [f"node rank={i} clique_alpha={alpha}" for i, alpha in zip(indices, alphas)]
    compute_multi_expansion_parallel(indices, 100000, alphas, labels)

def show_correlations_of_start_density_with_later_density():
    print("Showing relationship between early density and later density")
    indices = [i * 2500 for i in range(50)]
    show_correlation_parallel(indices, 4000, [50, 100, 200, 500, 1000, 2000])

def get_solutions_for_densities():
    graph = Graph.load_default_graph()
    print("Getting expanded node sets before threshold")
    sorted_nodes = sorted(graph.nodes.values(), key=lambda x: len(x.connections), reverse=True)
    base_index = [333, 8000, 10000, 17000, 55000][1]
    base_index = 31093
    start_node = sorted_nodes[base_index]
    threshold_sets, connections = expand_node_set([start_node], 100000, score_fn=clique_size_scorer_factory(0.6), thresholds=[1 / 2 ** i for i in range(12)])
    print(f"got {len(threshold_sets)} sets of sizes: {[len(s) for s in threshold_sets]}")
    for i, threshold_set in enumerate(threshold_sets):
        if i == 0:
            continue # this is not going to be optimal
        if i not in [4, 5, 6, 7]:
            continue
        with open(f"i={i} list (simple exansion from node_idx={base_index}).pkl", "wb") as f:
            pickle.dump([n.node_id for n in threshold_set], f)

if __name__ == "__main__":
    # show_correlations_of_start_density_with_later_density()
    #graph_and_compare_expansions()
    get_solutions_for_densities()
