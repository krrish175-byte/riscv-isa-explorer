import pytest
from tier2_crossref import normalize, extract_extensions_from_adoc

def test_normalize():
    assert normalize("rv_zba") == "zba"
    assert normalize("Zba") == "zba"
    assert normalize("ZBA") == "zba"
    assert normalize("rv32_zknd") == "zknd"
    assert normalize("rv64_zk") == "zk"
    assert normalize("M") == "m"
    assert normalize("rv_m") == "m"
    assert normalize("rv_i") == "i"

def test_extract_extensions_from_adoc(tmp_path):
    mock_content = """
    The Zba extension provides address generation.
    The Zbb extension adds bit manipulation.  
    The M extension provides multiplication.
    Extension [C] adds compressed instructions.
    """
    f = tmp_path / "test.adoc"
    f.write_text(mock_content)
    
    found = extract_extensions_from_adoc([str(f)])
    
    # Normalizing found set for easier comparison
    norm_found = {normalize(x) for x in found}
    
    assert "zba" in norm_found
    assert "zbb" in norm_found
    assert "m" in norm_found
    assert "c" in norm_found
