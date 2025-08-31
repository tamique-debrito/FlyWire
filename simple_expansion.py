import multiprocessing
from time import perf_counter
import matplotlib.pyplot as plt

from graph_class import Graph, Node
from local_clique_size import load_clique_sizes
from typing import Callable
import heapq
from typing import Callable, List, Set

def expand_node_set(initial_nodes: List, max_iters: int, score_fn: Callable | None):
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

    for _ in range(max_iters):
        while heap:
            neg_score, candidate = heapq.heappop(heap)
            if candidate in node_set:
                continue

            new_internal_connections = sum(1 for n in candidate.connections if n in node_set)
            node_set.add(candidate)
            internal_connections += new_internal_connections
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

    return node_set, connection_counts

def parallelizable_expand_node_set(seed_index, max_iters):
    print("Running parallel expand")
    graph = Graph.load_default_graph()
    sorted_nodes = sorted(graph.nodes.values(), key=lambda x: len(x.connections), reverse=True)
    node_set, connection_counts = expand_node_set([sorted_nodes[seed_index]], max_iters, clique_size_scorer_factory(0.5))
    return set(n.node_id for n in node_set), connection_counts

def draw_density_markers():
    for i in range(6):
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


def compute_multi_expansion(
    start_nodes: list[Node],
    max_iters: int,
    score_fns: list[Callable[[Node], float]],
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

    all_densities = []
    
    for start, score_fn, label in zip(start_nodes, score_fns, labels):
        print(f"Calculating graph for {label}...")
        _, conn_counts = expand_node_set([start], max_iters, score_fn=score_fn)
        x_vals = list(range(len(conn_counts)))  # number of nodes
        y_vals = map_connection_counts(conn_counts)
        all_densities.append(y_vals)
        if display: plt.plot(
            x_vals, y_vals,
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

def show_correlation(
    start_nodes: list[Node],
    max_iters: int,
    score_fns: list[Callable[[Node], float]],
    x_index: int,
    y_index: int,
    ):
    all_densities = compute_multi_expansion(start_nodes=start_nodes, max_iters=max_iters, score_fns=score_fns, labels=[str(f) for f in score_fns], display=False)
    x = [d[x_index] for d in all_densities]
    y = [d[y_index] for d in all_densities]

    plt.plot(x, y, marker="o", linestyle="-")
    draw_density_markers()
    plt.xlabel(f"Density after {x_index} iterations")
    plt.ylabel(f"Density after {y_index} iterations")
    plt.title(f"Density after {x_index} iterations vs density after {y_index} iterations")
    plt.legend()
    plt.grid(True)
    plt.show()


def show_correlation_parallel(
    start_nodes: list[int],
    max_iters: int,
    x_index: int,
    y_index: int,
    ):
    
    with multiprocessing.Pool(processes=16) as pool:
        results = pool.starmap(parallelizable_expand_node_set, [(seed_idx, max_iters) for seed_idx in start_nodes])
    all_densities = [result[1] for result in results]
    x = [d[x_index] for d in all_densities]
    y = [d[y_index] for d in all_densities]

    plt.plot(x, y, marker="o", linestyle="-")
    draw_density_markers()
    plt.xlabel(f"Density after {x_index} iterations")
    plt.ylabel(f"Density after {y_index} iterations")
    plt.title(f"Density after {x_index} iterations vs density after {y_index} iterations")
    plt.legend()
    plt.grid(True)
    plt.show()

LOCAL_CLIQUE_SIZE = load_clique_sizes()

def graph_and_compare_expansions():
    graph = Graph.load_default_graph()
    print("Comparing expansions of multiple nodes over iterations")
    sorted_nodes = sorted(graph.nodes.values(), key=lambda x: len(x.connections), reverse=True)
    indices = [1001, 6006, 10000, 20000, 30000, 40000, 50000, 60000]
    start_nodes = [sorted_nodes[idx] for idx in indices]
    median_node = sorted_nodes[len(sorted_nodes) // 2]

    #node_to_use = start_nodes[2]

    #plot_expansion([sorted_nodes[len(sorted_nodes) // 2]], 100, score_fn = score_fn1)
    #alphas = [0.1, 0.3, 0.5, 0.7, 0.9]
    alphas = [0.5 for _ in indices]
    score_functions = [clique_size_scorer_factory(alpha) for alpha in alphas]
    labels = [f"node rank={i} clique_alpha={alpha}" for i, alpha in zip(indices, alphas)]
    compute_multi_expansion(start_nodes, 3000, score_functions, labels)

def show_correlations_of_start_density_with_later_density():
    graph = Graph.load_default_graph()
    print("Showing relationship between early density and later density")
    sorted_nodes = sorted(graph.nodes.values(), key=lambda x: len(x.connections), reverse=True)
    indices = [10000] + [20000 + i * 2000 for i in range(2)]
    start_nodes = [sorted_nodes[idx] for idx in indices]

    alphas = [0.5 for _ in indices]
    score_functions = [clique_size_scorer_factory(alpha) for alpha in alphas]
    show_correlation(start_nodes, 1000, score_functions, 50, 990)

show_correlations_of_start_density_with_later_density()
#graph_and_compare_expansions()