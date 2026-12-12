import networkx as nx

path = candidate_networks.iloc[0]["path"]
graph = nx.read_graphml(path)
core = core_scores.iloc[0]["core"]

for node in graph:
    graph.nodes[node]["community"] = str(selected_partition[node])
    graph.nodes[node]["is_core"] = int(node in core)
    graph.nodes[node]["label"] = node

nx.write_graphml(graph, path.with_name(f"{path.stem}_gephi.graphml"))