import json
import os
from pathlib import Path

def parse_instructions(json_path: str) -> list[dict]:
    """
    Parses the instr_dict.json file and returns a list of instruction dictionaries.
    """
    if not os.path.exists(json_path):
        return []

    with open(json_path, 'r') as f:
        data = json.load(f)

    parsed_instrs = []
    for mnemonic, info in data.items():
        instr = {
            "mnemonic": mnemonic,
            "extensions": info.get("extension", []),
            "encoding": info.get("encoding", "unknown"),
            "match": info.get("match", "unknown"),
            "mask": info.get("mask", "unknown"),
            "deprecated": info.get("deprecated", False)
        }
        parsed_instrs.append(instr)
    
    return parsed_instrs

def group_by_extension(instructions: list) -> dict[str, list]:
    """
    Groups instructions by their extension tags.
    Instructions belonging to multiple extensions are included in all respective groups.
    """
    groups = {}
    for instr in instructions:
        for ext in instr["extensions"]:
            if ext not in groups:
                groups[ext] = []
            groups[ext].append(instr)
    return groups

def print_summary_table(groups: dict, output_path: str = "output/summary_table.txt"):
    """
    Prints a summary table of extensions and saves it to a file.
    """
    sorted_groups = sorted(
        groups.items(), 
        key=lambda x: len(x[1]), 
        reverse=True
    )

    lines = []
    header = f"{'Extension Tag':<20} | {'Count':<8} | {'Example Mnemonic':<20} | {'Deprecated'}"
    lines.append(header)
    lines.append("-" * len(header))

    for tag, instrs in sorted_groups:
        count = len(instrs)
        example = instrs[0]['mnemonic'] if instrs else "N/A"
        deprecated_count = sum(1 for i in instrs if i.get('deprecated'))
        lines.append(f"{tag:<20} | {count:<8} | {example:<20} | {deprecated_count} deprecated")

    content = "\n".join(lines)
    
    Path(os.path.dirname(output_path)).mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        f.write(content)
    
    return content

def find_multi_extension_instructions(instructions: list) -> list:
    """
    Finds instructions that belong to more than one extension.
    """
    shared = [i for i in instructions if len(i["extensions"]) > 1]
    # Sort by number of extensions descending
    return sorted(shared, key=lambda x: len(x["extensions"]), reverse=True)

def get_extension_stats(instructions: list, groups: dict) -> dict:
    """
    Computes various insights about the instruction set.
    """
    multi = find_multi_extension_instructions(instructions)
    most_shared = multi[0]["mnemonic"] if multi else "None"
    most_shared_count = len(multi[0]["extensions"]) if multi else 0
    
    # Most connected extension (shares most instructions with others)
    connections = {}
    for instr in multi:
        for ext in instr["extensions"]:
            connections[ext] = connections.get(ext, 0) + 1
    
    most_conn = sorted(connections.items(), key=lambda x: x[1], reverse=True)
    top_ext = most_conn[0][0] if most_conn else "None"
    top_ext_count = most_conn[0][1] if most_conn else 0

    return {
        "total_instructions": len(instructions),
        "total_extensions": len(groups),
        "most_shared_mnemonic": most_shared,
        "most_shared_count": most_shared_count,
        "most_connected_extension": top_ext,
        "connection_count": top_ext_count,
        "deprecated_total": sum(1 for i in instructions if i.get("deprecated"))
    }
