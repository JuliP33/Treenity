# run_iqtree_selected.py - Versión con extracción correcta de LogL

from pathlib import Path
import sys
import subprocess
import json
import re
from datetime import datetime
import time
import os

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from config import IQTREE_BIN


def run_iqtree_on_selected(alignment_dir, selected_configs_file, outdir, bootstrap=1000, alrt=1000,
                           status_callback=None):
    """
    Run IQTREE only on selected configurations - CON EXTRACCIÓN DE LOGL
    """

    def update_status(msg):
        if status_callback:
            status_callback(msg)
        print(msg)

    alignment_dir = Path(alignment_dir)
    outdir = Path(outdir)
    outdir.mkdir(exist_ok=True, parents=True)

    with open(selected_configs_file, 'r') as f:
        selected_configs = json.load(f)

    update_status(f"Running IQ-TREE on {len(selected_configs)} configurations...")

    results = []

    for i, config in enumerate(selected_configs, 1):
        config_name = config.get('config_name')

        update_status(f"  [{i}/{len(selected_configs)}] {config_name}...")

        aln_file = alignment_dir / f"{config_name}.fasta"
        if not aln_file.exists():
            update_status(f"    ERROR: Alignment not found: {aln_file}")
            continue

        config_outdir = outdir / config_name
        config_outdir.mkdir(exist_ok=True)

        try:
            iqtree_exe = str(Path(IQTREE_BIN).resolve())
            aln_path = str(aln_file.resolve())
            out_path = str((config_outdir / "iqtree").resolve())

            if not Path(iqtree_exe).exists():
                update_status(f"    ERROR: IQTREE not found: {iqtree_exe}")
                continue

            # ===== CONSTRUIR COMANDO =====
            cmd = [
                iqtree_exe,
                "-s", aln_path,
                "-m", "MFP",
                "-mset", "LG,WAG,JTT",
                "-mrate", "G",
                "-nstop", "5",
                "-nt", "2",
                "-pre", out_path
            ]

            if bootstrap >= 1000:
                cmd.extend(["-bb", str(bootstrap)])
                cmd.extend(["-alrt", str(alrt)])
            else:
                update_status(f"    Running without bootstrap (testing mode)")

            update_status(f"    Command: {' '.join(cmd)}")

            # ===== EJECUTAR =====
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                cwd=str(config_outdir)
            )

            output_lines = []
            for line in process.stdout:
                output_lines.append(line)
                if "Best-fit model" in line or "Log-likelihood" in line:
                    update_status(f"    {line.strip()[:100]}")

            process.wait()

            full_output = ''.join(output_lines)

            # ===== GUARDAR LOG =====
            log_file = config_outdir / "iqtree.log"
            with open(log_file, 'w') as f:
                f.write(full_output)

            if process.returncode != 0:
                update_status(f"    ERROR: IQTREE failed with code {process.returncode}")
                results.append({
                    'config_name': config_name,
                    'config': config,
                    'error': f'IQTREE failed with code {process.returncode}'
                })
                continue

            tree_file = config_outdir / "iqtree.treefile"

            # ===== EXTRAER LOGL DE MÚLTIPLES FUENTES =====
            logL = None
            model = None

            # 1. Buscar en el output completo
            logL_match = re.search(r"Log-likelihood of the tree:\s*(-?\d+\.\d+)", full_output)
            if logL_match:
                logL = float(logL_match.group(1))
                update_status(f"    LogL found in output: {logL:.2f}")

            # 2. Si no está en output, buscar en el archivo .log
            if logL is None and log_file.exists():
                with open(log_file, 'r') as f:
                    log_content = f.read()
                    logL_match = re.search(r"Log-likelihood of the tree:\s*(-?\d+\.\d+)", log_content)
                    if logL_match:
                        logL = float(logL_match.group(1))
                        update_status(f"    LogL found in log file: {logL:.2f}")

            # 3. Si no está en .log, buscar en .iqtree
            if logL is None:
                iqtree_file = config_outdir / "iqtree.iqtree"
                if iqtree_file.exists():
                    with open(iqtree_file, 'r') as f:
                        iqtree_content = f.read()
                        logL_match = re.search(r"Log-likelihood of the tree:\s*(-?\d+\.\d+)", iqtree_content)
                        if logL_match:
                            logL = float(logL_match.group(1))
                            update_status(f"    LogL found in .iqtree file: {logL:.2f}")

            # 4. Buscar modelo
            model_match = re.search(r"Best-fit model:\s*(\S+)", full_output)
            if model_match:
                model = model_match.group(1)

            # 5. Si no hay modelo, buscar en .log
            if model is None and log_file.exists():
                with open(log_file, 'r') as f:
                    log_content = f.read()
                    model_match = re.search(r"Best-fit model:\s*(\S+)", log_content)
                    if model_match:
                        model = model_match.group(1)

            # ===== GUARDAR RESULTADO =====
            result_data = {
                'config_name': config_name,
                'config': config,
                'log_likelihood': logL,
                'best_model': model,
                'tree_file': str(tree_file) if tree_file.exists() else None,
                'log_file': str(log_file)
            }

            results.append(result_data)

            if logL:
                update_status(f"    ✅ LogL: {logL:.2f}")
            else:
                update_status(f"    ⚠️ LogL not found in any file")
                # Mostrar archivos generados para diagnóstico
                update_status(f"    Files in {config_outdir}:")
                for f in config_outdir.iterdir():
                    update_status(f"      - {f.name} ({f.stat().st_size} bytes)")

            if model:
                update_status(f"    Model: {model}")

            # Pequeña pausa
            if i < len(selected_configs):
                time.sleep(1)

        except Exception as e:
            update_status(f"    ERROR: {str(e)[:200]}")
            results.append({
                'config_name': config_name,
                'config': config,
                'error': str(e)
            })

    # ===== GUARDAR RESULTADOS =====
    results_file = outdir / "iqtree_results.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    update_status(f"\nResults saved: {results_file}")

    # ===== RESUMEN =====
    update_status("\n" + "=" * 80)
    update_status("IQTREE RESULTS SUMMARY")
    update_status("=" * 80)

    valid_results = [r for r in results if r.get('log_likelihood') is not None]
    failed_results = [r for r in results if r.get('error')]

    if valid_results:
        valid_results.sort(key=lambda x: x['log_likelihood'])
        update_status(f"\n✅ {len(valid_results)} successful configurations")
        update_status("\nTOP 5 BY LOG-LIKELIHOOD:")
        for i, r in enumerate(valid_results[:5], 1):
            update_status(f"\n{i}. {r['config_name']}")
            update_status(f"   LogL: {r['log_likelihood']:.2f}")
            update_status(f"   Model: {r.get('best_model', 'N/A')}")
    else:
        update_status("\n❌ No successful configurations")

    if failed_results:
        update_status(f"\n❌ {len(failed_results)} failed configurations:")
        for r in failed_results[:5]:
            update_status(f"   - {r['config_name']}: {r.get('error', 'Unknown error')}")

    return results


if __name__ == "__main__":
    alignment_dir = r"F:\UGTs_junio\output\bmge_optimization\bmge_comparison"
    selected_configs_file = r"F:\UGTs_junio\output\bmge_optimization\selected_configs.json"
    outdir = r"F:\UGTs_junio\output\bmge_optimization\iqtree_selected"

    results = run_iqtree_on_selected(
        alignment_dir=alignment_dir,
        selected_configs_file=selected_configs_file,
        outdir=outdir,
        bootstrap=100,
        alrt=100
    )