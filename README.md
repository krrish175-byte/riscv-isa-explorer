# RISC-V ISA Explorer

![RISC-V](https://img.shields.io/badge/ISA-RISC--V-blue)
![Python](https://img.shields.io/badge/Python-3.8%2B-green)
![Challenge](https://img.shields.io/badge/Challenge-LFX%20Mentorship-orange)

A complete Python project built for the LFX Mentorship Coding Challenge. This tool explores the RISC-V Instruction Set Landscape by parsing metadata, cross-referencing with the official manual, and visualizing extension relationships.

## Features

- **Tier 1: Instruction set Parsing**: Reads `instr_dict.json`, groups instructions by extension tags, and identifies shared instructions.
- **Tier 2: Cross-Reference**: Clones the official RISC-V ISA manual, scans AsciiDoc source files for extensions, and performs normalized cross-referencing.
- **Tier 3: Graph Visualization**: Generates a relationship graph showing which extensions share instructions, including a Mermaid diagram output.

## Prerequisites

- **Python 3.8+**
- **Git** (for cloning the ISA manual)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Run all tiers
python main.py

# Run specific tiers
python main.py --tier 1
python main.py --tier 2
python main.py --tier 3

# Specify custom JSON file
python main.py --json my_instr_dict.json

# Run unit tests
python -m pytest tests/ -v
```

## Design Decisions

### Normalization Strategy
Normalization is critical because naming conventions differ between metadata (`rv_zba`) and manual text (`Zba`). This project follows a 7-step normalization rule:
1. Lowecasing (e.g., `Zba` -> `zba`).
2. Stripping `rv_`, `rv32_`, and `rv64_` prefixes.
3. Mapping single-letter extensions (e.g., `rv_m` -> `m`).
4. Stripping trailing punctuation found in prose.

### Multi-Extension Instructions
Certain instructions like `andn` belong to 5+ extensions simultaneously (e.g., `rv_zbb`, `rv_zkn`, `rv_zks`, `rv_zk`, `rv_zbkb`). The tool identifies these "bridge" instructions to build the extension relationship graph in Tier 3.

### Relationship Graphing
An edge is created between two extensions if they share at least one instruction. For the Mermaid visualization, a filter is applied (minimum 2 shared instructions) to keep the diagram readable.

## Why This Matters to the LFX Project

The RISC-V Mentorship project brief notes that over 100 extension tags from the `riscv-opcodes` metadata currently remain unlinked due to naming mismatches or missing manual references. 

This tool directly addresses that problem. By running our **Reconciliation Analysis**, we have identified:
- **32 Extensions in JSON** (e.g., `zicbo`, `zbp`) that are unlinked and do not appear in the manual under known aliases.
- **High-Interest Candidates in Manual** (e.g., `zaamo`, `zfinx`) that appear in the documentation but lack corresponding entries in the instruction metadata.

This surfaces the exact "coverage gap" that the mentorship aims to resolve, providing a prioritized TODO list for the reconciliation task.

## Sample Output

### Summary Table (`output/summary_table.txt`)
```text
Extension Tag        | Count    | Example Mnemonic     | Deprecated
-----------------------------------------------------------------------
rv_v                 | 673      | vadd_vv              | 0 deprecated
rv_zbb               | 42       | andn                 | 0 deprecated
...
```

### Cross-Reference Report (`output/cross_reference_report.txt`)
```text
SUMMARY: 42 matched, 3 in JSON only, 5 in manual only

MATCHED EXTENSIONS:
  - zba
  - zbb
...
```

## Known Limitations
- The regex used for `.adoc` files may miss extension names mentioned purely in complex prose.
- Some extensions in the manual are referred to by descriptive names rather than formal tags.