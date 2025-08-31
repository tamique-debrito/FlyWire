"Not actually tried yet"
from typing import Callable, List, Set

class NodeGroup:
    def __init__(self, seed_node, score_fn: Callable):
        self.node_set: Set = {seed_node}
        self.internal_connections: int = 0
        self.connection_history: List[int] = []
        self.score_fn = score_fn
        self.active = True
        if score_fn is not None:
            # Attach current node set to the score function if supported
            self.score_fn.node_set = self.node_set

    def compute_internal_connections(self):
        """Recalculate from scratch and initialize history."""
        self.internal_connections = sum(
            1 for node in self.node_set for n in node.connections if n in self.node_set
        ) // 2
        self.connection_history = [self.internal_connections]

    def get_best_candidate(self):
        """Find the best next node to add, or None if no candidates."""
        candidate_nodes: Set = set()
        for node in self.node_set:
            candidate_nodes.update(node.connections)
        candidate_nodes -= self.node_set
        if not candidate_nodes:
            return None
        return max(
            candidate_nodes,
            key=self.score_fn if self.score_fn is not None
            else lambda node: (
                sum(1 for n in node.connections if n in self.node_set),
                len(node.connections),
            ),
        )

    def add_node(self, node):
        """Add a node and update internal connection count/history."""
        new_internal_connections = sum(1 for n in node.connections if n in self.node_set)
        self.node_set.add(node)
        self.internal_connections += new_internal_connections
        self.connection_history.append(self.internal_connections)


def expand_multiple_groups(seed_nodes: List, max_iters: int, score_fn: Callable):
    groups = [NodeGroup(seed, score_fn) for seed in seed_nodes]
    for group in groups:
        group.compute_internal_connections()

    assigned_nodes = {seed: groups[i] for i, seed in enumerate(seed_nodes)}

    for _ in range(max_iters):
        all_inactive = True
        for group in groups:
            if not group.active:
                continue
            all_inactive = False
            candidate = group.get_best_candidate()
            if candidate is None:
                group.active = False
                continue

            if candidate in assigned_nodes:
                # Node already belongs to another group -> stop expanding this group
                group.active = False
                continue

            # Assign and expand
            assigned_nodes[candidate] = group
            group.add_node(candidate)

        if all_inactive:
            break

    return groups
