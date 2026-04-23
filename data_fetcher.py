import os
import subprocess
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def fetch_isa_manual(target_dir: str = "riscv-isa-manual") -> str:
    """
    Clones the RISC-V ISA manual repository if it doesn't already exist.
    """
    repo_url = "https://github.com/riscv/riscv-isa-manual"
    
    if os.path.exists(target_dir):
        logging.info(f"ISA Manual already exists in {target_dir}. Skipping clone.")
        return target_dir

    logging.info(f"Cloning RISC-V ISA Manual into {target_dir}...")
    try:
        subprocess.run(
            ["git", "clone", "--depth=1", repo_url, target_dir],
            check=True,
            capture_output=True,
            text=True
        )
        logging.info("Clone successful.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to clone repository: {e.stderr}")
        raise RuntimeError(f"Could not fetch ISA manual: {e.stderr}")

    return target_dir
