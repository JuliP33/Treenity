# pipeline/bmge.py
import subprocess
from pathlib import Path
from config import BMGE_JAR


def run_bmge(
        input_fasta,
        output_fasta,
        block_size=5,
        window_size=3,
        entropy_threshold=0.5,
        matrix="BLOSUM62",
        gap_rate=0.5,
        status_callback=None
):
    """
    Run BMGE with all parameters
    """

    input_fasta = Path(input_fasta).resolve()
    output_fasta = Path(output_fasta).resolve()

    if not input_fasta.exists():
        raise FileNotFoundError(f"Input BMGE file not found: {input_fasta}")

    output_fasta.parent.mkdir(parents=True, exist_ok=True)

    # Check if BMGE exists
    bmge_path = Path(BMGE_JAR)
    if not bmge_path.exists():
        raise FileNotFoundError(f"BMGE not found at: {bmge_path}")

    cmd = [
        "java", "-jar", str(bmge_path),
        "-i", str(input_fasta),
        "-t", "AA",
        "-b", str(block_size),
        "-w", str(window_size),
        "-e", str(entropy_threshold),
        "-m", matrix,
        "-g", str(gap_rate),
        "-o", str(output_fasta)
    ]

    print(f"Running BMGE: {' '.join(cmd)}")

    # Execute
    result = subprocess.run(cmd, capture_output=True, text=True)

    # Show output
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)

    if result.returncode != 0:
        raise subprocess.CalledProcessError(result.returncode, cmd)

    print(f"BMGE completed: {output_fasta}")