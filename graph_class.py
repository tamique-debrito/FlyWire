from collections import Counter

class Node:
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.connections = set()  # use set to avoid duplicate edges

    def add_connection(self, other: "Node"):
        self.connections.add(other)

    def __repr__(self):
        return f"Node({self.node_id}, connections={[n.node_id for n in self.connections]})"

    def __hash__(self) -> int:
        return int(self.node_id)

    def __lt__(self, other): return self.__hash__() < other.__hash__()
    def __le__(self, other): return self.__hash__() <= other.__hash__()
    def __gt__(self, other): return self.__hash__() > other.__hash__()
    def __ge__(self, other): return self.__hash__() >= other.__hash__()

class Graph:
    def __init__(self):
        self.nodes = {}

    @staticmethod
    def load_default_graph():
        filename = "edges.csv"
        return load_graph_from_file(filename)

    def get_or_create_node(self, node_id: str) -> Node:
        if node_id not in self.nodes:
            self.nodes[node_id] = Node(node_id)
        return self.nodes[node_id]

    def add_edge(self, id1: str, id2: str):
        node1 = self.get_or_create_node(id1)
        node2 = self.get_or_create_node(id2)
        # undirected graph, add both ways
        node1.add_connection(node2)
        node2.add_connection(node1)

    def summary(self):
        num_nodes = len(self.nodes)
        # each edge counted twice (u→v and v→u), so divide by 2
        num_edges = sum(len(node.connections) for node in self.nodes.values()) // 2
        return {
            "num_nodes": num_nodes,
            "num_edges": num_edges
        }

    def degree_distribution(self):
        # Count how many nodes have each degree
        degree_counts = Counter(len(node.connections) for node in self.nodes.values())
        # Return as sorted list of (degree, count)
        return sorted(degree_counts.items())

    def __repr__(self):
        return f"Graph(nodes={list(self.nodes.keys())})"


def load_graph_from_file(filename: str) -> Graph:
    graph = Graph()
    with open(filename, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            id1, id2 = line.split(",")
            graph.add_edge(id1.strip(), id2.strip())
    return graph


# Example usage:
if __name__ == "__main__":
    filename = "edges.csv"
    graph = load_graph_from_file(filename)
    print(graph.summary())
    print(graph.degree_distribution())