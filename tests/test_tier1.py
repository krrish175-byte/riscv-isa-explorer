import pytest
import json
import os
from tier1_parser import parse_instructions, group_by_extension, find_multi_extension_instructions

MOCK_JSON = {
    "add": {"encoding": "...", "variable_fields": ["rd","rs1","rs2"],
            "extension": ["rv_i"], "match": "0x33", "mask": "0xfe00707f"},
    "andn": {"encoding": "...", "variable_fields": ["rd","rs1","rs2"],
             "extension": ["rv_zbb","rv_zkn","rv_zks","rv_zk","rv_zbkb"],
             "match": "0x40007033", "mask": "0xfe00707f"},
    "mul": {"encoding": "...", "variable_fields": ["rd","rs1","rs2"],
            "extension": ["rv_m"], "match": "0x2000033", "mask": "0xfe00707f"},
    "slo": {"encoding": "...", "variable_fields": ["rd","rs1","rs2"],
            "extension": ["rv_zbb"], "match": "0x20001033", 
            "mask": "0xfe00707f", "deprecated": True}
}

@pytest.fixture
def mock_json_file(tmp_path):
    d = tmp_path / "data"
    d.mkdir()
    f = d / "instr_dict.json"
    f.write_text(json.dumps(MOCK_JSON))
    return str(f)

def test_parse_instructions(mock_json_file):
    instrs = parse_instructions(mock_json_file)
    assert len(instrs) == 4
    
    slo = next(i for i in instrs if i["mnemonic"] == "slo")
    assert slo["deprecated"] is True
    
    add = next(i for i in instrs if i["mnemonic"] == "add")
    assert add["deprecated"] is False

def test_group_by_extension(mock_json_file):
    instrs = parse_instructions(mock_json_file)
    groups = group_by_extension(instrs)
    
    assert "andn" in [i["mnemonic"] for i in groups["rv_zbb"]]
    assert "slo" in [i["mnemonic"] for i in groups["rv_zbb"]]
    assert "andn" in [i["mnemonic"] for i in groups["rv_zkn"]]
    assert len(groups["rv_zbb"]) == 2

def test_find_multi_extension_instructions(mock_json_file):
    instrs = parse_instructions(mock_json_file)
    multi = find_multi_extension_instructions(instrs)
    
    assert len(multi) == 1
    assert multi[0]["mnemonic"] == "andn"
    assert len(multi[0]["extensions"]) == 5
    
    # rv_i group does NOT appear in multi-extension results
    assert "add" not in [i["mnemonic"] for i in multi]
