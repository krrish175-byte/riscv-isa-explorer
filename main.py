import argparse
import time
import logging
import os
from pathlib import Path

from data_fetcher import fetch_isa_manual
from tier1_parser import (
    parse_instructions, 
    group_by_extension, 
    print_summary_table, 
    find_multi_extension_instructions,
    get_extension_stats
)
from tier2_crossref import (
    cross_reference, 
    print_cross_reference_report
)
from tier3_graph import (
    build_extension_graph, 
    print_text_graph, 
    generate_mermaid_diagram
)

def run_tier1(json_path):
    print("\n--- Running Tier 1: Instruction Set Parsing ---")
    instrs = parse_instructions(json_path)
    if not instrs:
        print(f"Error: Could not find or parse {json_path}")
        return []
    
    groups = group_by_extension(instrs)
    summary = print_summary_table(groups)
    print("Summary table generated in output/summary_table.txt")
    
    stats = get_extension_stats(instrs, groups)
    print(f"\n--- ISA Statistics ---")
    print(f"Total Instructions: {stats['total_instructions']}")
    print(f"Unique Extensions:  {stats['total_extensions']}")
    print(f"Most Shared:        {stats['most_shared_mnemonic']} ({stats['most_shared_count']} groups)")
    print(f"Most Connected Ext: {stats['most_connected_extension']} ({stats['connection_count']} overlaps)")
    print(f"Deprecated Count:   {stats['deprecated_total']}")
    
    multi = find_multi_extension_instructions(instrs)
    print(f"Found {len(multi)} instructions belonging to multiple extensions.")
    if multi:
        top_multi = multi[0]
        print(f"Example: {top_multi['mnemonic']} → {top_multi['extensions']}")
        
    return instrs

def run_tier2(json_path, manual_dir):
    print("\n--- Running Tier 2: Cross-Reference with ISA Manual ---")
    if not manual_dir:
        manual_dir = fetch_isa_manual()
    
    results = cross_reference(json_path, manual_dir)
    print_cross_reference_report(results)
    print(f"Cross-reference report generated in output/cross_reference_report.txt")
    print(f"Result: {results['summary']}")

def run_tier3(json_path):
    print("\n--- Running Tier 3: Extension Graphing ---")
    instrs = parse_instructions(json_path)
    if not instrs:
        print(f"Error: Could not find or parse {json_path}")
        return
        
    graph = build_extension_graph(instrs)
    print_text_graph(graph)
    generate_mermaid_diagram(graph)
    print("Text graph generated in output/extension_graph.txt")
    print("Mermaid diagram generated in output/graph.md")

def main():
    parser = argparse.ArgumentParser(
        description='RISC-V ISA Explorer — LFX Mentorship Challenge'
    )
    parser.add_argument('--tier', choices=['1','2','3','all'], 
                        default='all')
    parser.add_argument('--json', default='instr_dict.json',
                        help='Path to instr_dict.json')
    parser.add_argument('--manual-dir', default=None,
                        help='Path to already-cloned riscv-isa-manual')
    args = parser.parse_args()
    
    Path("output").mkdir(exist_ok=True)
    
    print("=" * 60)
    print("RISC-V ISA Explorer — LFX Mentorship Challenge")
    print("=" * 60)
    
    start = time.time()
    
    if args.tier in ('1', 'all'):
        run_tier1(args.json)
    if args.tier in ('2', 'all'):
        run_tier2(args.json, args.manual_dir)
    if args.tier in ('3', 'all'):
        run_tier3(args.json)
    
    print(f"\nTotal runtime: {time.time()-start:.2f}s")

if __name__ == '__main__':
    main()
