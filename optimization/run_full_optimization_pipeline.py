# optimization/run_full_optimization_pipeline.py
"""
Full optimization pipeline - No filters, selects best configurations automatically
"""
from pathlib import Path
import sys
import json
import shutil
import subprocess
from datetime import datetime
import pandas as pd
import re
import time

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline.alignment import run_mafft
from pipeline.qc.alignment_qc_report import analyze_alignment
from config import BMGE_JAR, IQTREE_BIN
from optimization.select_best_configs import select_best_configs_simple
from optimization.run_iqtree_selected import run_iqtree_on_selected


def run_bmge_simple(input_fasta, output_fasta, block_size=5, window_size=3,
                    entropy_threshold=0.5, matrix="BLOSUM62", gap_rate=0.5):
    """Run BMGE with specific parameters"""
    input_fasta = Path(input_fasta).resolve()
    output_fasta = Path(output_fasta).resolve()

    if not input_fasta.exists():
        raise FileNotFoundError(f"Input BMGE file not found: {input_fasta}")

    output_fasta.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "java", "-jar", str(BMGE_JAR),
        "-i", str(input_fasta),
        "-t", "AA",
        "-b", str(block_size),
        "-w", str(window_size),
        "-e", str(entropy_threshold),
        "-m", matrix,
        "-g", str(gap_rate),
        "-o", str(output_fasta)
    ]

    subprocess.run(cmd, check=True, capture_output=True)


def test_bmge_configs(fasta_file, outdir, bmge_configs, verbose=True):
    """
    Test multiple BMGE configurations
    """

    fasta_file = Path(fasta_file)
    outdir = Path(outdir)

    if not fasta_file.exists():
        raise FileNotFoundError(f"FASTA file not found: {fasta_file}")

    bmge_dir = outdir / "02_bmge_results" / "bmge_comparison"
    bmge_dir.mkdir(exist_ok=True, parents=True)

    if verbose:
        print(f"   BMGE output: {bmge_dir}")
        print(f"   Testing {len(bmge_configs)} configurations")

    results = []

    for i, config in enumerate(bmge_configs, 1):
        block_size = config.get('block_size', 5)
        window_size = config.get('window_size', 3)
        entropy = config.get('entropy', 0.5)
        matrix = config.get('matrix', 'BLOSUM62')
        gap_rate = config.get('gap_rate', 0.5)

        config_name = f"b{block_size}_w{window_size}_e{str(entropy).replace('.', '')}_{matrix}"
        if gap_rate != 0.5:
            config_name += f"_g{str(gap_rate).replace('.', '')}"

        if verbose:
            print(f"  {i}/{len(bmge_configs)}: {config_name}")

        bmge_file = bmge_dir / f"{config_name}.fasta"

        try:
            cmd = [
                "java", "-jar", str(BMGE_JAR),
                "-i", str(fasta_file),
                "-t", "AA",
                "-b", str(block_size),
                "-w", str(window_size),
                "-e", str(entropy),
                "-m", matrix,
                "-g", str(gap_rate),
                "-o", str(bmge_file)
            ]

            subprocess.run(cmd, check=True, capture_output=True)

            if bmge_file.exists() and bmge_file.stat().st_size > 0:
                if verbose:
                    print(f"    ✅ Completed ({bmge_file.stat().st_size} bytes)")

                from pipeline.qc.alignment_qc_report import compare_bmge_trimming
                bmge_stats = compare_bmge_trimming(fasta_file, bmge_file, verbose=False)

                result = {
                    'config': config,
                    'config_name': config_name,
                    'bmge_stats': bmge_stats,
                    'bmge_file': str(bmge_file)
                }

                stats_file = bmge_dir / f"{config_name}_stats.json"
                with open(stats_file, 'w') as f:
                    json.dump({
                        'config': config,
                        'stats': bmge_stats,
                        'result': result
                    }, f, indent=2)

                results.append(result)
            else:
                if verbose:
                    print(f"    ⚠️ Empty output")
                results.append({
                    'config': config,
                    'config_name': config_name,
                    'error': 'Empty output'
                })

        except Exception as e:
            if verbose:
                print(f"    ❌ Error: {e}")
            results.append({
                'config': config,
                'config_name': config_name,
                'error': str(e)
            })

    if verbose:
        successful = [r for r in results if 'error' not in r]
        print(f"\n   ✅ BMGE: {len(successful)} successful, {len(results) - len(successful)} failed")

    return results


def generate_final_report(results, outdir, best):
    """Generate simple HTML report - CON MANEJO DE RESULTADOS VACÍOS"""
    from pathlib import Path
    from datetime import datetime

    outdir = Path(outdir)

    # ===== EXTRAER RESULTADOS VÁLIDOS =====
    valid = []
    for r in results:
        if isinstance(r, dict):
            logL = r.get('log_likelihood')
            if logL is not None:
                valid.append(r)

    # ===== ORDENAR POR LOGL =====
    valid.sort(key=lambda x: x.get('log_likelihood', float('inf')))

    # ===== TÍTULO =====
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Optimization Report</title>
        <style>
            body {{ font-family: Arial; margin: 30px; background: #f5f5f5; }}
            .container {{ max-width: 1400px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }}
            h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; }}
            .best {{ background: #d4edda; padding: 20px; border-radius: 5px; border-left: 5px solid #28a745; margin: 20px 0; }}
            table {{ width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 12px; }}
            th {{ background: #3498db; color: white; padding: 10px; text-align: left; }}
            td {{ padding: 8px; border-bottom: 1px solid #ddd; }}
            tr:hover {{ background: #f5f5f5; }}
            .best-row {{ background: #d4edda !important; }}
            .timestamp {{ color: #888; font-size: 12px; }}
            .warning {{ background: #fff3cd; padding: 20px; border-radius: 5px; border-left: 5px solid #ffc107; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Optimization Results</h1>
            <p class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    """

    # ===== SI HAY RESULTADOS VÁLIDOS =====
    if valid:
        if best is None:
            best = valid[0]

        html += f"""
            <div class="best">
                <h2>Best Configuration</h2>
                <p><strong>{best.get('config_name', 'Unknown')}</strong></p>
                <p>LogL: {best.get('log_likelihood', 0):.2f} | Model: {best.get('best_model', 'N/A')}</p>
                <p>Parameters: b={best.get('config', {}).get('block_size')}, w={best.get('config', {}).get('window_size')}, 
                   e={best.get('config', {}).get('entropy')}, m={best.get('config', {}).get('matrix')}</p>
            </div>
        """

        html += """
            <h2>Results</h2>
            <table>
                <thead>
                    <tr><th>#</th><th>Config</th><th>-b</th><th>-w</th><th>-e</th><th>-m</th><th>LogL</th><th>Model</th></tr>
                </thead>
                <tbody>
        """
        for i, r in enumerate(valid[:20], 1):
            is_best = "class='best-row'" if best and r.get('config_name') == best.get('config_name') else ""
            config = r.get('config', {})
            logL = r.get('log_likelihood', 0)
            html += f"""
                <tr {is_best}>
                    <td>{i}</td>
                    <td><strong>{r.get('config_name', 'Unknown')}</strong></td>
                    <td>{config.get('block_size', '-')}</td>
                    <td>{config.get('window_size', '-')}</td>
                    <td>{config.get('entropy', '-')}</td>
                    <td>{config.get('matrix', '-')}</td>
                    <td>{logL:.2f}</td>
                    <td>{r.get('best_model', 'N/A')}</td>
                </tr>
            """
        html += "</tbody></table>"

    else:
        # ===== SIN RESULTADOS VÁLIDOS =====
        html += """
            <div class="warning">
                <h2>⚠️ No results found</h2>
                <p>IQ-TREE may not have completed successfully.</p>
                <p>Check the IQ-TREE logs in the output directory.</p>
                <ul>
        """
        for r in results:
            if r.get('error'):
                html += f"<li><strong>{r.get('config_name', 'Unknown')}:</strong> {r.get('error')}</li>"
        html += """
                </ul>
            </div>
        """

    html += """
        </div>
    </body>
    </html>
    """

    with open(outdir / "final_report.html", 'w') as f:
        f.write(html)


def run_full_optimization(
        fasta_file,
        outdir,
        bmge_configs,
        top_n=10,
        bootstrap=1000,
        verbose=True,
        status_callback=None
):
    """
    Run full optimization pipeline - NO FILTERS
    """

    def update_status(msg):
        if status_callback:
            status_callback(msg)
        if verbose:
            print(msg)

    outdir = Path(outdir)
    outdir.mkdir(exist_ok=True, parents=True)

    aln_dir = outdir / "01_alignment"
    bmge_dir = outdir / "02_bmge_results"
    selected_dir = outdir / "03_selected_configs"
    iqtree_dir = outdir / "04_iqtree_results"
    final_dir = outdir / "05_final_results"

    for d in [aln_dir, bmge_dir, selected_dir, iqtree_dir, final_dir]:
        d.mkdir(exist_ok=True)

    if verbose:
        print("\n" + "=" * 80)
        print("OPTIMIZATION PIPELINE")
        print("=" * 80)
        print(f"Input: {fasta_file}")
        print(f"Configurations: {len(bmge_configs)}")
        print(f"Top N: {top_n}")
        print("=" * 80)

    # ===== MAFFT =====
    update_status("Running MAFFT alignment...")
    alignment_file = aln_dir / "alignment.fasta"
    run_mafft(fasta_file, alignment_file)

    data = analyze_alignment(alignment_file)
    if verbose:
        print(f"   {data['n_seqs']} seqs, {data['n_positions']} positions")

    # ===== BMGE =====
    update_status("Testing BMGE configurations...")

    bmge_results = test_bmge_configs(
        fasta_file=alignment_file,
        outdir=outdir,
        bmge_configs=bmge_configs,
        verbose=verbose
    )

    # ===== GENERAR GRÁFICOS BMGE PARA CADA CONFIGURACIÓN =====
    update_status("Generating BMGE plots for each configuration...")

    bmge_comparison_dir = outdir / "02_bmge_results" / "bmge_comparison"

    # Buscar todos los archivos .fasta generados por BMGE
    bmge_fasta_files = list(bmge_comparison_dir.glob("*.fasta"))

    for bmge_fasta in bmge_fasta_files:
        try:
            from pipeline.qc.alignment_qc_report import generate_bmge_comparison_plot

            # Generar gráfico para esta configuración
            plot_file = generate_bmge_comparison_plot(
                original_aln=alignment_file,
                trimmed_aln=bmge_fasta,
                outdir=bmge_fasta.parent / bmge_fasta.stem
            )

            if plot_file and plot_file.exists():
                if verbose:
                    print(f"   ✅ BMGE plot: {plot_file}")
            else:
                if verbose:
                    print(f"   ⚠️ Could not generate plot for {bmge_fasta.name}")

        except Exception as e:
            if verbose:
                print(f"   ❌ Error generating BMGE plot: {e}")

    # ===== Select best =====
    update_status(f"Selecting top {top_n} configurations...")

    selected_configs = select_best_configs_simple(
        results_dir=bmge_comparison_dir,
        top_n=top_n,
        output_file=selected_dir / "selected_configs.json",
        verbose=verbose
    )

    if not selected_configs:
        print("ERROR: No configurations selected")
        return None

    # ===== IQTREE =====
    update_status(f"Running IQ-TREE on {len(selected_configs)} configurations...")

    iqtree_results = run_iqtree_on_selected(
        alignment_dir=bmge_comparison_dir,
        selected_configs_file=selected_dir / "selected_configs.json",
        outdir=iqtree_dir,
        bootstrap=bootstrap,
        alrt=bootstrap,
        status_callback=status_callback
    )

    # ===== GENERAR REPORTE DE COMPARACIÓN IQTREE =====
    update_status("Generating IQ-TREE comparison report...")
    try:
        from optimization.compare_iqtrees import compare_iqtrees

        comparison_report = compare_iqtrees(
            results_dir=iqtree_dir,
            output_dir=final_dir,
            top_n=top_n
        )
        if verbose:
            print(f"   ✅ IQ-TREE comparison report generated")
    except Exception as e:
        if verbose:
            print(f"   ⚠️ Could not generate comparison report: {e}")

    # ===== Find best =====
    update_status("Finding best configuration...")

    valid = [r for r in iqtree_results if r.get('log_likelihood') is not None]

    if valid:
        valid.sort(key=lambda x: x['log_likelihood'])
        best = valid[0]

        if verbose:
            print(f"\n   BEST CONFIGURATION:")
            print(f"   {best['config_name']}")
            print(f"   LogL: {best['log_likelihood']:.2f}")
            print(f"   Model: {best.get('best_model', 'N/A')}")

        if best.get('tree_file'):
            src = Path(best['tree_file'])
            if src.exists():
                dst = final_dir / "best_tree.treefile"
                shutil.copy(src, dst)
                print(f"   Tree: {dst}")
    else:
        best = None

    # ===== Report =====
    update_status("Generating final report...")
    generate_final_report(iqtree_results, final_dir, best)

    if verbose:
        print("\n" + "=" * 80)
        print("OPTIMIZATION COMPLETE")
        print("=" * 80)
        print(f"Report: {final_dir / 'final_report.html'}")

    return {
        'alignment': alignment_file,
        'selected_configs': selected_configs,
        'iqtree_results': iqtree_results,
        'best_config': best
    }


if __name__ == "__main__":
    # Default configurations to test
    configs = [
        {'block_size': 3, 'window_size': 3, 'entropy': 0.5, 'matrix': 'BLOSUM62'},
        {'block_size': 5, 'window_size': 3, 'entropy': 0.5, 'matrix': 'BLOSUM62'},
        {'block_size': 7, 'window_size': 3, 'entropy': 0.5, 'matrix': 'BLOSUM62'},
        {'block_size': 3, 'window_size': 5, 'entropy': 0.5, 'matrix': 'BLOSUM62'},
        {'block_size': 3, 'window_size': 3, 'entropy': 0.3, 'matrix': 'BLOSUM62'},
        {'block_size': 3, 'window_size': 3, 'entropy': 0.7, 'matrix': 'BLOSUM62'},
        {'block_size': 3, 'window_size': 3, 'entropy': 0.5, 'matrix': 'BLOSUM45'},
        {'block_size': 3, 'window_size': 3, 'entropy': 0.5, 'matrix': 'BLOSUM50'},
        {'block_size': 3, 'window_size': 3, 'entropy': 0.5, 'matrix': 'BLOSUM80'},
    ]

    result = run_full_optimization(
        fasta_file=r"F:\UGTs_mayo_26-20260519T192030Z-3-001\UGTs_mayo_26\alias_revised_ensembl_seqs_unique_one_isoform_per_gene.fasta",
        outdir=r"F:\UGTs_mayo_26-20260519T192030Z-3-001\UGTs_mayo_26\output_optimization",
        bmge_configs=configs,
        top_n=5,
        bootstrap=1000,
        verbose=True
    )