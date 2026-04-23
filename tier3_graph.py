import os
from pathlib import Path

def build_extension_graph(instructions: list) -> dict:
    """
    Builds a graph where extensions are nodes and edges represent shared instructions.
    """
    graph = {}
    
    for instr in instructions:
        exts = instr.get("extensions", [])
        mnemonic = instr.get("mnemonic")
        
        if len(exts) < 2:
            # Check for isolated extensions
            for ext in exts:
                if ext not in graph:
                    graph[ext] = {}
            continue
            
        # Create edges between every pair
        for i in range(len(exts)):
            for j in range(i + 1, len(exts)):
                u, v = exts[i], exts[j]
                
                if u not in graph: graph[u] = {}
                if v not in graph: graph[v] = {}
                
                if v not in graph[u]: graph[u][v] = []
                if u not in graph[v]: graph[v][u] = []
                
                graph[u][v].append(mnemonic)
                graph[v][u].append(mnemonic)
                
    return graph

def print_text_graph(graph: dict, output_path: str = "output/extension_graph.txt"):
    """
    Formats the graph as text.
    """
    lines = []
    processed_edges = set()
    isolated = []
    
    for u in sorted(graph.keys()):
        neighbors = graph[u]
        if not neighbors:
            isolated.append(u)
            continue
            
        for v in sorted(neighbors.keys()):
            edge = tuple(sorted((u, v)))
            if edge not in processed_edges:
                shared = neighbors[v]
                mnemonics = ", ".join(shared[:5])
                if len(shared) > 5:
                    mnemonics += f", ... (+{len(shared)-5} more)"
                lines.append(f"{u} ─── {v} ({len(shared)} shared: {mnemonics})")
                processed_edges.add(edge)
                
    if isolated:
        lines.append(f"\nIsolated extensions (no shared instructions): {isolated}")
        
    content = "\n".join(lines)
    Path(os.path.dirname(output_path)).mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        f.write(content)
        
    return content

def generate_mermaid_diagram(graph: dict, output_path: str = "output/graph.md"):
    """
    Generates a Mermaid TD diagram of the extension graph.
    """
    lines = ["graph TD"]
    processed_edges = set()
    
    # Subgraph for Crypto extensions as requested
    crypto_exts = {"rv_zk", "rv_zkn", "rv_zks", "rv_zbkb", "rv_zbkc", "rv_zbkx", "rv32_zknd", "rv32_zkne", "rv32_zk", "rv32_zkn"}
    present_crypto = [ext for ext in crypto_exts if ext in graph]
    
    if present_crypto:
        lines.append('  subgraph Crypto ["Crypto Extensions"]')
        lines.append(f"    {', '.join(present_crypto)}")
        lines.append("  end")

    for u in sorted(graph.keys()):
        for v in sorted(graph[u].keys()):
            edge = tuple(sorted((u, v)))
            if edge not in processed_edges:
                shared_count = len(graph[u][v])
                if shared_count >= 2: # Filter clutter
                    lines.append(f"  {u} --- {v}")
                    processed_edges.add(edge)
                    
    content = "```mermaid\n" + "\n".join(lines) + "\n```"
    Path(os.path.dirname(output_path)).mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        f.write(content)
        
    return content
