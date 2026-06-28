# pipeline/alignment.py - Con status_callback

import subprocess
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config import MAFFT_BIN


def run_mafft(input_fasta, output_fasta, status_callback=None):
    """Run MAFFT alignment"""

    def update_status(msg):
        if status_callback:
            status_callback(msg)

    input_fasta = Path(input_fasta).resolve()
    output_fasta = Path(output_fasta).resolve()

    if not input_fasta.exists():
        raise FileNotFoundError(f"Input FASTA not found: {input_fasta}")

    output_fasta.parent.mkdir(parents=True, exist_ok=True)

    # Find MAFFT
    mafft_path = Path(MAFFT_BIN)
    if not mafft_path.exists():
        import shutil
        mafft_in_path = shutil.which("mafft")
        if mafft_in_path:
            mafft_path = Path(mafft_in_path)
        else:
            raise FileNotFoundError(f"MAFFT not found at {MAFFT_BIN} or in PATH")

    print(f"Using MAFFT: {mafft_path}")
    update_status(f"MAFFT: aligning sequences...")


    cmd = f'"{mafft_path}" --auto "{input_fasta}"'
    print(f"Running: {cmd}")

    start_time = time.time()

    with open(output_fasta, "w") as out:
        result = subprocess.run(
            cmd,
            shell=True,
            stdout=out,
            stderr=subprocess.PIPE,
            text=True,
            timeout=3600
        )

    elapsed = time.time() - start_time
    print(f"MAFFT completed in {elapsed:.1f} seconds")

    if result.returncode != 0:
        print(f"MAFFT error (code {result.returncode})")
        if result.stderr:
            print(f"Error: {result.stderr}")
        raise subprocess.CalledProcessError(result.returncode, cmd)

    print(f"Output: {output_fasta}")
    update_status(f"MAFFT complete ({elapsed:.1f}s)")