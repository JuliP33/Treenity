# pipeline/phylogeny.py
from config import IQTREE_BIN
import subprocess
from pathlib import Path


def run_iqtree(alignment, outdir, bootstrap=1000, alrt=1000, redo=False):
    """Run IQ-TREE to build phylogenetic tree"""

    alignment = Path(alignment)
    outdir = Path(outdir)

    if not alignment.exists():
        raise FileNotFoundError(f"Alignment file not found: {alignment}")

    outdir.mkdir(parents=True, exist_ok=True)

    # Check if IQTREE exists
    iqtree_path = Path(IQTREE_BIN)
    if not iqtree_path.exists():
        raise FileNotFoundError(f"IQTREE not found at: {iqtree_path}")

    # Check alignment
    from Bio import AlignIO
    try:
        aln = AlignIO.read(alignment, "fasta")
        seq_len = aln.get_alignment_length()
        n_seqs = len(aln)
        print(f"Alignment: {n_seqs} sequences, {seq_len} positions")
    except:
        pass

    # Execute w/o bootstrap
    if bootstrap < 1000:
        print(f"NOTE: Bootstrap {bootstrap} is below 1000 (IQ-TREE minimum).")
        print("Running without bootstrap (quick test mode).")

        cmd = [
            str(iqtree_path),
            "-s", str(alignment),
            "-m", "MFP",
            "-nt", "AUTO",
            "-pre", str(outdir / "iqtree")
        ]

        # Intentar con -safe también
        cmd.append("-safe")

        if redo:
            cmd.append("--redo")

        print(f"Running IQTREE (no bootstrap): {' '.join(cmd)}")

        try:
            subprocess.run(cmd, check=True)
            print(f"IQTREE completed (no bootstrap) in: {outdir}")
            return
        except subprocess.CalledProcessError as e:
            print(f"IQTREE without bootstrap failed: {e}")


            print("\nTrying with fixed model (LG)...")
            simple_cmd = [
                str(iqtree_path),
                "-s", str(alignment),
                "-m", "LG",
                "-nt", "AUTO",
                "-pre", str(outdir / "iqtree")
            ]
            simple_cmd.append("-safe")
            if redo:
                simple_cmd.append("--redo")

            try:
                subprocess.run(simple_cmd, check=True)
                print(f"IQTREE completed with fixed model in: {outdir}")
            except subprocess.CalledProcessError as e2:
                print(f"Fixed model also failed: {e2}")
                raise
            return

    # If bootstrap >= 1000
    cmd = [
        str(iqtree_path),
        "-s", str(alignment),
        "-m", "MFP",
        "-bb", str(bootstrap),
        "-alrt", str(alrt),
        "-nt", "AUTO",
        "-pre", str(outdir / "iqtree")
    ]

    cmd.append("-safe")

    if redo:
        cmd.append("--redo")

    print(f"Running IQTREE: {' '.join(cmd)}")

    try:
        subprocess.run(cmd, check=True)
        print(f"IQTREE completed in: {outdir}")
    except subprocess.CalledProcessError as e:
        print(f"IQTREE failed with exit code {e.returncode}")

        # Try w/o SH-aLRT
        print("\nTrying without SH-aLRT...")
        cmd_no_alrt = [
            str(iqtree_path),
            "-s", str(alignment),
            "-m", "MFP",
            "-bb", str(bootstrap),
            "-nt", "AUTO",
            "-pre", str(outdir / "iqtree")
        ]
        cmd_no_alrt.append("-safe")
        if redo:
            cmd_no_alrt.append("--redo")

        try:
            subprocess.run(cmd_no_alrt, check=True)
            print(f"IQTREE completed without SH-aLRT in: {outdir}")
            return
        except subprocess.CalledProcessError as e2:
            print(f"IQTREE without SH-aLRT also failed: {e2}")

            # Último intento: modelo fijo con bootstrap
            print("\nTrying with fixed model (LG)...")
            simple_cmd = [
                str(iqtree_path),
                "-s", str(alignment),
                "-m", "LG",
                "-bb", str(bootstrap),
                "-nt", "AUTO",
                "-pre", str(outdir / "iqtree")
            ]
            simple_cmd.append("-safe")
            if redo:
                simple_cmd.append("--redo")

            try:
                subprocess.run(simple_cmd, check=True)
                print(f"IQTREE completed with fixed model in: {outdir}")
            except subprocess.CalledProcessError as e3:
                print(f"Fixed model also failed: {e3}")
                raise