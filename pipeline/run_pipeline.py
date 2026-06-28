# pipeline/run_pipeline.py
from pathlib import Path
from pipeline.alignment import run_mafft
from pipeline.bmge import run_bmge
from pipeline.phylogeny import run_iqtree
from pipeline.qc.phylo_report import generate_phylo_report


def run_pipeline(
        fasta,
        outdir,
        bmge_block=5,
        bmge_window=3,
        bmge_entropy=0.5,
        bmge_matrix="BLOSUM62",
        bmge_gap=0.5,
        bootstrap=1000,
        alrt=1000,
        iqtree_redo=False,
        generate_bmge_plot=True,
        status_callback=None
):
    """
    Run complete phylogenetic pipeline
    """

    def update_status(msg):
        if status_callback:
            status_callback(msg)
        print(msg)

    outdir = Path(outdir)
    outdir.mkdir(exist_ok=True, parents=True)

    aln = outdir / "alignment.fasta"
    trim = outdir / "alignment_bmge.fasta"

    print("\n" + "=" * 60)
    print("PHYLOGENETIC PIPELINE")
    print("=" * 60)
    print(f"FASTA: {fasta}")
    print(f"Output: {outdir}")
    print(
        f"BMGE: block={bmge_block}, window={bmge_window}, entropy={bmge_entropy}, matrix={bmge_matrix}, gap={bmge_gap}")
    print(f"Bootstrap: {bootstrap}")
    print(f"IQ-TREE Redo: {iqtree_redo}")
    print("=" * 60)

    # ===== MAFFT =====
    update_status("Running MAFFT alignment...")
    print("\n1. MAFFT alignment...")
    run_mafft(fasta, aln)

    # ===== BMGE =====
    update_status("Running BMGE trimming...")
    print("\n2. BMGE trimming...")
    run_bmge(
        input_fasta=aln,
        output_fasta=trim,
        block_size=bmge_block,
        window_size=bmge_window,
        entropy_threshold=bmge_entropy,
        matrix=bmge_matrix,
        gap_rate=bmge_gap
    )

    # ===== IQ-TREE =====
    update_status("Running IQ-TREE phylogeny...")
    print("\n3. IQ-TREE phylogeny...")
    run_iqtree(trim, outdir, bootstrap=bootstrap, alrt=alrt, redo=iqtree_redo)

    # ===== QC =====
    update_status("Generating QC report...")
    print("\n4. QC Analysis...")
    tree_file = outdir / "iqtree.treefile"
    log_file = outdir / "iqtree.log"

    generate_phylo_report(
        tree_file=tree_file,
        iqtree_log=log_file,
        outdir=outdir
    )

    # ===== BMGE PLOT =====
    print(f"\n[DEBUG] generate_bmge_plot = {generate_bmge_plot}")
    print(f"[DEBUG] aln exists: {aln.exists()}")
    print(f"[DEBUG] trim exists: {trim.exists()}")

    if generate_bmge_plot:
        update_status("Generating BMGE comparison plot...")
        print("\n5. Generating BMGE comparison plot...")
        try:
            from pipeline.qc.alignment_qc_report import generate_bmge_comparison_plot
            print("[DEBUG] Import successful")
            plot_file = generate_bmge_comparison_plot(
                original_aln=aln,
                trimmed_aln=trim,
                outdir=outdir
            )
            print(f"[DEBUG] plot_file returned: {plot_file}")
            if plot_file and plot_file.exists():
                print(f"   ✅ BMGE plot saved: {plot_file}")
            else:
                print(f"   ⚠️ BMGE plot not generated")
        except Exception as e:
            print(f"   ❌ Error generating BMGE plot: {e}")
            import traceback
            traceback.print_exc()

    update_status("Complete!")
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)
    print(f"Report: {outdir / 'qc_phylo_report.html'}")
    if generate_bmge_plot:
        bmge_plot = outdir / "bmge_comparison.png"
        if bmge_plot.exists():
            print(f"BMGE plot: {bmge_plot}")
        else:
            print(f"BMGE plot: NOT GENERATED")