This is my submission to the ["Max Quasi-Cliques Challenge"](https://codex.flywire.ai/app/max_clique_challenge) on the FlyWire graph.
I took a very heuristic approach, mainly focused on greedily expanding subgraphs based on a heuristic priority starting with nodes that had a higher degree.
The heuristic that ended up working the best for me was the size of the largest clique the node is a part of plus the number of node connections back into the currently built-up subgraph. (except for delta0=1 where I just directly found the maximum clique out of the higher-degree nodes)
