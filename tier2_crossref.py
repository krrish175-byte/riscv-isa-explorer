import re
import os
import json
from pathlib import Path

def extract_extensions_from_adoc(adoc_files: list) -> set[str]:
    """
    Scans a list of .adoc files for extension names using regex.
    """
    found = set()
    # Patterns specified in the prompt
    patterns = [
        r'\bZ[a-z][a-z0-9_]*\b',           # Z-extensions
        r'\[[MFADCQVHIA]\]',               # [M], [F], etc.
        r'Extension\s+[MFADCQVHIA]\b',     # "Extension M"
        r'\b[MFADCQVHIA]\s+extension\b',   # "M extension"
        r'\brv_[a-z0-9_]+\b',               # rv_ prefixed
        r'\brv(?:32|64)_[a-z0-9_]+\b',     # rv32_/rv64_ prefixed
        r'\bRVA\d+[A-Z]*\b',                # Profile names RVA22U
        r'\bRVB\d+[A-Z]*\b'                 # Profile names RVB
    ]
    
    for file_path in adoc_files:
        if not os.path.exists(file_path):
            continue
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                for pattern in patterns:
                    matches = re.finditer(pattern, content, re.IGNORECASE)
                    for match in matches:
                        m = match.group()
                        # Extract the actual extension tag
                        if '[' in m and ']' in m:
                            clean_m = m.strip('[]')
                        elif 'extension' in m.lower():
                            # Handles "Extension M" or "M extension"
                            parts = m.split()
                            if parts[0].lower() == "extension":
                                clean_m = parts[1]
                            else:
                                clean_m = parts[0]
                        else:
                            clean_m = m
                        
                        found.add(clean_m)
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            
    return found

def normalize(name: str) -> str:
    """
    Normalizes extension names according to specified rules.
    """
    # 1. Lowercase
    n = name.lower()
    
    # 2-4. Strip rv_/rv32_/rv64_ prefix
    orig = n
    if n.startswith("rv_"):
        n = n[3:]
    elif n.startswith("rv32_"):
        n = n[5:]
    elif n.startswith("rv64_"):
        n = n[5:]
        
    # 6. Known single-letter aliases (handle before stripping 'z' if applicable)
    # But wait, prompt says "m -> m, rv_m -> m, M -> m"
    # If it was "rv_m" -> "m", and we stripped "rv_", it's already "m".
    
    # 7. Strip trailing punctuation
    n = n.rstrip('.,;:')
    
    return n

def cross_reference(instr_json_path: str, adoc_dir: str):
    """
    Cross-references extensions in JSON vs manual sources.
    """
    # 1. Get tags from JSON
    if os.path.exists(instr_json_path):
        with open(instr_json_path, 'r') as f:
            data = json.load(f)
        json_tags = set()
        for info in data.values():
            for ext in info.get("extension", []):
                json_tags.add(ext)
    else:
        json_tags = set()

    # 2. Get tags from Manual
    adoc_files = []
    if adoc_dir and os.path.exists(adoc_dir):
        for root, _, files in os.walk(adoc_dir):
            for file in files:
                if file.endswith(".adoc"):
                    adoc_files.append(os.path.join(root, file))
    
    manual_tags = extract_extensions_from_adoc(adoc_files)

    # 3. Normalize both
    norm_json = {}
    for tag in json_tags:
        norm = normalize(tag)
        if norm not in norm_json:
            norm_json[norm] = []
        norm_json[norm].append(tag)

    # Filtering Manual Tags to reduce noise
    filtered_manual = set()
    blacklist = {"extension", "high", "access", "lui", "zero", "zeroed", "zeroes", "zeroing", "zeroness", "zeroth"}
    for tag in manual_tags:
        clean = tag.strip('_').lower()
        # Filter out obvious false positives and internal anchors with many underscores
        if clean in blacklist or len(clean) < 1 or clean.count('_') > 2:
            continue
        filtered_manual.add(tag)

    norm_manual = {}
    for tag in filtered_manual:
        norm = normalize(tag)
        if norm not in norm_manual:
            norm_manual[norm] = []
        norm_manual[norm].append(tag)

    json_norm_set = set(norm_json.keys())
    manual_norm_set = set(norm_manual.keys())

    matched = sorted(list(json_norm_set & manual_norm_set))
    json_only = sorted(list(json_norm_set - manual_norm_set))
    manual_only = sorted(list(manual_norm_set - json_norm_set))

    # Notes for non-trivial transformations
    notes = []
    for norm, origs in {**norm_json, **norm_manual}.items():
        for orig in origs:
            if orig.lower() != norm:
                notes.append((orig, norm))

    # Identify "High Interest Candidates" from Manual Only
    # These are tags that start with 'z' or 'v' and look like real extensions
    candidates = [m for m in manual_only if m.startswith(('z', 'v')) and '_' not in m]

    return {
        "matched": matched,
        "json_only": json_only,
        "manual_only": manual_only,
        "matched_count": len(matched),
        "json_only_count": len(json_only),
        "manual_only_count": len(manual_only),
        "candidates": sorted(candidates),
        "summary": f"{len(matched)} matched, {len(json_only)} in JSON only, {len(manual_only)} in manual (after filtering)",
        "normalization_notes": sorted(list(set(notes)))
    }

def print_cross_reference_report(result: dict, output_path: str = "output/cross_reference_report.txt"):
    """
    Generates a report of the cross-reference results.
    """
    lines = []
    lines.append("="*60)
    lines.append("RISC-V Extension Cross-Reference & Reconciliation Report")
    lines.append("="*60)
    lines.append(f"\nSUMMARY: {result['summary']}\n")

    lines.append("MATCHED EXTENSIONS (Perfect Sync):")
    for m in result['matched']:
        lines.append(f"  - {m}")

    lines.append("\nJSON ONLY - POTENTIAL UNLINKED TAGS (Primary Reconciliation Target):")
    lines.append("(Present in metadata but not found in manual sources)")
    for j in result['json_only']:
        lines.append(f"  - {j}")

    lines.append("\nHIGH-INTEREST CANDIDATES FROM MANUAL (Manual Only):")
    lines.append("(Tags found in manual that may need JSON encoding entries)")
    for c in result['candidates']:
        lines.append(f"  - {c}")

    lines.append("\nALL OTHER MANUAL REFERENCES (Potential False Positives/Internal Labels):")
    others = sorted(list(set(result['manual_only']) - set(result['candidates'])))
    for m in others[:20]: # Limit noise in display
        lines.append(f"  - {m}")
    if len(others) > 20:
        lines.append(f"  ... and {len(others)-20} more internal labels.")

    content = "\n".join(lines)
    Path(os.path.dirname(output_path)).mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        f.write(content)
    
    return content
