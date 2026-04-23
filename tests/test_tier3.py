import pytest
from tier3_graph import build_extension_graph

def test_build_extension_graph():
    instructions = [
        {"mnemonic": "andn", "extensions": ["rv_zbb","rv_zkn","rv_zbkb"]},
        {"mnemonic": "orn",  "extensions": ["rv_zbb","rv_zkn","rv_zbkb"]},
        {"mnemonic": "add",  "extensions": ["rv_i"]},
    ]
    
    graph = build_extension_graph(instructions)
    
    # rv_zbb connects to rv_zkn
    assert "rv_zkn" in graph["rv_zbb"]
    # rv_zkn connects to rv_zbb (undirected)
    assert "rv_zbb" in graph["rv_zkn"]
    
    # edge rv_zbb <-> rv_zkn has ["andn","orn"]
    assert set(graph["rv_zbb"]["rv_zkn"]) == {"andn", "orn"}
    
    # rv_i has no connections (isolated)
    assert graph["rv_i"] == {}
    
    # add does NOT appear in any edge
    for neighbors in graph.values():
        for m_list in neighbors.values():
            assert "add" not in m_list
