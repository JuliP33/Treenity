# optimization/compare_iqtrees.py
from pathlib import Path
import json
import re
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime


def read_iqtree_results(results_dir):
    """Lee todos los resultados de IQ-TREE de un directorio"""

    results_dir = Path(results_dir)

    if not results_dir.exists():
        print(f"❌ Directorio no encontrado: {results_dir}")
        return []

    # Buscar archivos .iqtree en todas las subcarpetas
    iqtree_files = list(results_dir.rglob("*.iqtree"))

    # Si no hay .iqtree, buscar .log
    if not iqtree_files:
        iqtree_files = list(results_dir.rglob("*.log"))

    if not iqtree_files:
        print(f"   ⚠️ No se encontraron archivos de IQ-TREE en {results_dir}")
        return []

    print(f"\n🔍 Buscando archivos IQ-TREE en: {results_dir}")
    print(f"   Encontrados: {len(iqtree_files)} archivos")

    results = []

    for iqtree_file in iqtree_files:
        config_dir = iqtree_file.parent
        config_name = config_dir.name

        try:
            content = iqtree_file.read_text()

            logL_match = re.search(r"Log-likelihood of the tree:\s*(-?\d+\.\d+)", content)
            logL = float(logL_match.group(1)) if logL_match else None

            model_match = re.search(r"Best-fit model:\s*(\S+)", content)
            model = model_match.group(1) if model_match else None

            params = extract_params_from_name(config_name)

            tree_file = config_dir / "iqtree.treefile"

            result = {
                'config_name': config_name,
                'log_likelihood': logL,
                'best_model': model,
                'tree_file': str(tree_file) if tree_file.exists() else None,
                'config_dir': str(config_dir),
                **params
            }

            results.append(result)

            if logL:
                print(f"   ✅ {config_name}: LogL={logL:.2f}")
            else:
                print(f"   ⚠️ {config_name}: LogL no encontrado")

        except Exception as e:
            print(f"   ❌ Error leyendo {config_name}: {e}")

    return results


def extract_params_from_name(config_name):
    """Extrae parámetros BMGE del nombre de la configuración"""
    params = {
        'block_size': '-',
        'window_size': '-',
        'entropy': '-',
        'matrix': '-',
        'gap_rate': '-'
    }

    try:
        parts = config_name.split('_')
        for part in parts:
            if part.startswith('b'):
                params['block_size'] = part[1:]
            elif part.startswith('w'):
                params['window_size'] = part[1:]
            elif part.startswith('e'):
                e_val = part[1:]
                if len(e_val) == 2:
                    params['entropy'] = f"{e_val[0]}.{e_val[1]}"
                else:
                    params['entropy'] = e_val
            elif part.startswith('g'):
                params['gap_rate'] = part[1:]
            elif part in ['BLOSUM30', 'BLOSUM35', 'BLOSUM40', 'BLOSUM45', 'BLOSUM50',
                          'BLOSUM55', 'BLOSUM60', 'BLOSUM62', 'BLOSUM65', 'BLOSUM70',
                          'BLOSUM75', 'BLOSUM80', 'BLOSUM85', 'BLOSUM90', 'BLOSUM95']:
                params['matrix'] = part
    except:
        pass

    return params


def compare_iqtrees(results_dir, output_dir=None, top_n=10):
    """Compara todos los resultados de IQ-TREE y genera reporte"""

    results_dir = Path(results_dir)
    output_dir = Path(output_dir) if output_dir else results_dir
    output_dir.mkdir(exist_ok=True, parents=True)

    results = read_iqtree_results(results_dir)

    if not results:
        print("❌ No se encontraron resultados de IQ-TREE")
        return None

    valid = [r for r in results if r['log_likelihood'] is not None]

    if not valid:
        print("⚠️ No se encontraron Log-Likelihood en los resultados")
        return None

    valid.sort(key=lambda x: x['log_likelihood'])

    df = pd.DataFrame(valid)

    # Mostrar resultados
    print("\n" + "=" * 70)
    print("📊 IQ-TREE RESULTS COMPARISON")
    print("=" * 70)
    print(f"Total configuraciones: {len(valid)}")
    print("=" * 70)

    print(f"\n🏆 TOP {top_n} BY LOG-LIKELIHOOD:")
    print("-" * 70)

    for i, row in df.head(top_n).iterrows():
        print(f"\n{i + 1}. {row['config_name']}")
        print(f"   Log-Likelihood: {row['log_likelihood']:.2f}")
        print(f"   Model: {row['best_model']}")
        print(f"   Params: b={row['block_size']}, w={row['window_size']}, "
              f"e={row['entropy']}, m={row['matrix']}")

    best = df.iloc[0]

    print("\n" + "=" * 70)
    print("🏆 BEST CONFIGURATION")
    print("=" * 70)
    print(f"   Name: {best['config_name']}")
    print(f"   Log-Likelihood: {best['log_likelihood']:.2f}")
    print(f"   Model: {best['best_model']}")
    print(f"   Parameters:")
    print(f"      Block Size (-b): {best['block_size']}")
    print(f"      Window Size (-w): {best['window_size']}")
    print(f"      Entropy (-e): {best['entropy']}")
    print(f"      Matrix (-m): {best['matrix']}")
    print(f"      Gap Rate (-g): {best['gap_rate']}")

    # Guardar resultados
    csv_file = output_dir / "iqtree_comparison.csv"
    df.to_csv(csv_file, index=False)
    print(f"\n📁 CSV guardado: {csv_file}")

    # Guardar mejor configuración
    json_file = output_dir / "best_config.json"
    with open(json_file, 'w') as f:
        json.dump(best.to_dict(), f, indent=2)
    print(f"📁 Best config guardado: {json_file}")

    # Copiar mejor árbol
    if best.get('tree_file'):
        import shutil
        src = Path(best['tree_file'])
        if src.exists():
            dst = output_dir / "best_tree.treefile"
            shutil.copy(src, dst)
            print(f"📁 Best tree copied: {dst}")

    # Generar HTML
    generate_html_report(df, best, output_dir)

    return df, best


def generate_html_report(df, best, output_dir):
    """Genera reporte HTML"""

    print("\n📄 Generating HTML...")

    table_rows = ""
    for i, row in df.head(20).iterrows():
        is_best = "class='best'" if i == 0 else ""
        table_rows += f"""
            <tr {is_best}>
                <td>{i + 1}</td>
                <td><strong>{row['config_name']}</strong></td>
                <td>{row['block_size']}</td>
                <td>{row['window_size']}</td>
                <td>{row['entropy']}</td>
                <td>{row['matrix']}</td>
                <td>{row['gap_rate']}</td>
                <td>{row['log_likelihood']:.2f}</td>
                <td>{row['best_model']}</td>
            </tr>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>IQ-TREE Comparison Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 30px; background: #f5f5f5; }}
            .container {{ max-width: 1400px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }}
            h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; }}
            .best-config {{ background: #d4edda; padding: 20px; border-radius: 5px; border-left: 5px solid #28a745; margin: 20px 0; }}
            table {{ width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 12px; }}
            th {{ background: #3498db; color: white; padding: 10px; text-align: left; }}
            td {{ padding: 8px; border-bottom: 1px solid #ddd; }}
            tr:hover {{ background: #f5f5f5; }}
            .best {{ background: #d4edda !important; }}
            .timestamp {{ color: #888; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>IQ-TREE Comparison Report</h1>
            <p class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>

            <div class="best-config">
                <h2>Best Configuration</h2>
                <p><strong>{best['config_name']}</strong></p>
                <p>Log-Likelihood: {best['log_likelihood']:.2f}</p>
                <p>Model: {best['best_model']}</p>
                <p><strong>BMGE Parameters:</strong></p>
                <ul>
                    <li><strong>Block Size (-b):</strong> {best['block_size']}</li>
                    <li><strong>Window Size (-w):</strong> {best['window_size']}</li>
                    <li><strong>Entropy (-e):</strong> {best['entropy']}</li>
                    <li><strong>Matrix (-m):</strong> {best['matrix']}</li>
                    <li><strong>Gap Rate (-g):</strong> {best['gap_rate']}</li>
                </ul>
            </div>

            <h2>Results Table</h2>
            <table>
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Configuration</th>
                        <th>-b</th>
                        <th>-w</th>
                        <th>-e</th>
                        <th>-m</th>
                        <th>-g</th>
                        <th>LogL</th>
                        <th>Model</th>
                    </tr>
                </thead>
                <tbody>
                    {table_rows}
                </tbody>
            </table>
        </div>
    </body>
    </html>
    """

    html_file = output_dir / "iqtree_comparison_report.html"
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"   ✅ HTML saved: {html_file}")


if __name__ == "__main__":
    results_dir = r"F:\UGTs_junio\output\bmge_optimization\iqtree_selected"
    compare_iqtrees(results_dir)