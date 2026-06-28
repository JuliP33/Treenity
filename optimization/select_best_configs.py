# optimization/select_best_configs.py
from pathlib import Path
import json
import pandas as pd
import re


def select_best_configs_simple(results_dir, top_n=10, output_file=None, verbose=True):
    """
    Select best configurations - SIEMPRE devuelve una lista
    """
    import json
    import pandas as pd

    results_dir = Path(results_dir)

    if not results_dir.exists():
        print(f"ERROR: Directory does not exist: {results_dir}")
        return []

    # Buscar archivos .fasta
    fasta_files = list(results_dir.glob("*.fasta"))

    if not fasta_files:
        print(f"ERROR: No .fasta files found in {results_dir}")
        return []

    all_data = []

    for fasta_file in fasta_files:
        config_name = fasta_file.stem

        # Extraer params del nombre
        parts = config_name.split('_')
        block_size = window_size = entropy = matrix = gap_rate = '-'
        for part in parts:
            if part.startswith('b'):
                block_size = part[1:]
            elif part.startswith('w'):
                window_size = part[1:]
            elif part.startswith('e'):
                e_val = part[1:]
                entropy = f"{e_val[0]}.{e_val[1]}" if len(e_val) == 2 else e_val
            elif part.startswith('g'):
                gap_rate_str = part[1:]  # <-- Definir gap_rate_str aquí
                if len(gap_rate_str) == 2 and gap_rate_str.startswith('0'):
                    gap_rate = f"{gap_rate_str[0]}.{gap_rate_str[1]}"
                else:
                    gap_rate = gap_rate_str
            elif part in ['BLOSUM30', 'BLOSUM35', 'BLOSUM40', 'BLOSUM45', 'BLOSUM50',
                          'BLOSUM55', 'BLOSUM60', 'BLOSUM62', 'BLOSUM65', 'BLOSUM70',
                          'BLOSUM75', 'BLOSUM80', 'BLOSUM85', 'BLOSUM90', 'BLOSUM95']:
                matrix = part

        # Leer stats
        stats_file = fasta_file.parent / f"{config_name}_stats.json"
        if stats_file.exists():
            try:
                with open(stats_file, 'r') as f:
                    data = json.load(f)
                    stats = data.get('stats', {})
                    trimmed_len = stats.get('trimmed_length', 0)
            except:
                trimmed_len = fasta_file.stat().st_size // 100
        else:
            trimmed_len = fasta_file.stat().st_size // 100

        all_data.append({
            'config_name': config_name,
            'block_size': block_size if block_size != '-' else 3,
            'window_size': window_size if window_size != '-' else 3,
            'entropy': entropy if entropy != '-' else 0.5,
            'matrix': matrix if matrix != '-' else 'BLOSUM62',
            'gap_rate': gap_rate if gap_rate != '-' else 0.5,
            'trimmed_length': trimmed_len,
            'fasta_file': str(fasta_file)
        })

    if not all_data:
        return []

    df = pd.DataFrame(all_data)
    df_sorted = df.sort_values('trimmed_length', ascending=False)
    top_configs = df_sorted.head(top_n)

    # Convertir a lista de diccionarios
    selected_configs = []
    for _, row in top_configs.iterrows():
        selected_configs.append({
            'block_size': row['block_size'],
            'window_size': row['window_size'],
            'entropy': row['entropy'],
            'matrix': row['matrix'],
            'gap_rate': row['gap_rate'],
            'config_name': row['config_name'],
            'trimmed_length': row['trimmed_length'],
            'fasta_file': row['fasta_file']
        })

    if verbose:
        print(f"\n✅ Selected {len(selected_configs)} configurations:")
        for i, cfg in enumerate(selected_configs):
            print(f"   {i + 1}. {cfg['config_name']} (length: {cfg['trimmed_length']})")

    if output_file:
        output_file = Path(output_file)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump(selected_configs, f, indent=2)

    return selected_configs