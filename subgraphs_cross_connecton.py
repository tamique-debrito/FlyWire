"Not actualy tried out yet"

from typing import List, Dict, Tuple

def compute_cross_connectivities(node_groups: List[List]):
    results: Dict[Tuple[int, int], Dict[str, int]] = {}

    group_sets = [set(g) for g in node_groups]

    for i in range(len(node_groups)):
        for j in range(i + 1, len(node_groups)):
            A = group_sets[i]
            B = group_sets[j]

            overlap = A & B

            A_prime = A - overlap
            B_prime = B - overlap
            cross_conn = 0
            for node in A_prime:
                cross_conn += sum(1 for n in node.connections if n in B_prime)

            results[(i, j)] = {
                "overlap": len(overlap),
                "cross_connections": cross_conn,
            }

    for (i, j), stats in results.items():
        print(f"Groups {i}-{j}: overlap={stats['overlap']}, cross-connections={stats['cross_connections']}")

    return results

if __name__ == "__main__":
    compute_cross_connectivities()