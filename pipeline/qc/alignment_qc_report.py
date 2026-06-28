# pipeline/qc/alignment_qc_report.py
from Bio import AlignIO
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import json
import re
import traceback
from collections import Counter


def analyze_alignment(alignment_file):
    """Analiza un alineamiento múltiple y devuelve estadísticas detalladas"""

    alignment_file = Path(alignment_file)

    if not alignment_file.exists():
        raise FileNotFoundError(f"Archivo no encontrado: {alignment_file}")

    if alignment_file.stat().st_size == 0:
        raise ValueError(f"El archivo {alignment_file} está vacío")

    try:
        alignment = AlignIO.read(alignment_file, "fasta")
    except ValueError as e:
        raise ValueError(f"Error leyendo el alineamiento: {e}")

    seqs = list(alignment)

    if len(seqs) == 0:
        raise ValueError("No se encontraron secuencias en el archivo")

    seq_matrix = np.array([list(str(seq.seq).upper()) for seq in seqs])
    n_seqs, n_positions = seq_matrix.shape

    if n_positions == 0:
        raise ValueError("El alineamiento no tiene posiciones")

    is_gap = seq_matrix == '-'

    conservation = []
    gap_frequency = []
    amino_acid_diversity = []

    for pos in range(n_positions):
        col = seq_matrix[:, pos]
        non_gap = col[col != '-']

        gap_freq = np.sum(col == '-') / n_seqs
        gap_frequency.append(gap_freq)

        if len(non_gap) > 0:
            counts = Counter(non_gap)
            max_freq = max(counts.values()) / len(non_gap)
            conservation.append(max_freq)
            amino_acid_diversity.append(len(counts))
        else:
            conservation.append(0)
            amino_acid_diversity.append(0)

    return {
        'alignment': alignment,
        'seq_matrix': seq_matrix,
        'n_seqs': n_seqs,
        'n_positions': n_positions,
        'seq_names': [seq.id for seq in seqs],
        'conservation': np.array(conservation),
        'gap_frequency': np.array(gap_frequency),
        'amino_acid_diversity': np.array(amino_acid_diversity),
        'is_gap': is_gap,
        'sequences': [str(seq.seq).upper() for seq in seqs]
    }

def compare_bmge_trimming(original_aln, trimmed_aln, verbose=False,
                          block_size=None, window_size=None,
                          entropy=None, matrix=None, gap_rate=None):
    """
    Compara el alineamiento original con el de BMGE.
    Si verbose=False, no imprime cada posición.
    """

    print("\n" + "=" * 60)
    print("COMPARING ALIGNMENTS")
    print("=" * 60)

    # Cargar alineamientos
    orig = AlignIO.read(original_aln, "fasta")
    trim = AlignIO.read(trimmed_aln, "fasta")

    orig_seqs = [str(record.seq).upper() for record in orig]
    trim_seqs = [str(record.seq).upper() for record in trim]

    orig_len = len(orig_seqs[0])
    trim_len = len(trim_seqs[0])
    n_seqs = len(orig_seqs)

    print(f"   Sequences: {n_seqs}")
    print(f"   Original length: {orig_len}")
    print(f"   Trimmed length: {trim_len}")
    print(f"   Difference: {orig_len - trim_len}")

    # Crear columnas
    orig_columns = []
    for pos in range(orig_len):
        col = ''.join([seq[pos] for seq in orig_seqs])
        orig_columns.append(col)

    trim_columns = []
    for pos in range(trim_len):
        col = ''.join([seq[pos] for seq in trim_seqs])
        trim_columns.append(col)

    # Comparar columnas
    conserved_positions = []
    trim_idx = 0

    for orig_idx, orig_col in enumerate(orig_columns):
        if trim_idx < trim_len:
            trim_col = trim_columns[trim_idx]

            if orig_col == trim_col:
                conserved_positions.append(orig_idx)
                trim_idx += 1
                if verbose and orig_idx % 100 == 0:
                    print(f"   Progress: {orig_idx}/{orig_len}")
            else:
                found = False
                for next_idx in range(trim_idx + 1, min(trim_idx + 20, trim_len)):
                    if orig_col == trim_columns[next_idx]:
                        conserved_positions.append(orig_idx)
                        trim_idx = next_idx + 1
                        found = True
                        break
                if not found:
                    pass
        else:
            pass

    # Asegurar que tenemos exactamente trim_len posiciones conservadas
    if len(conserved_positions) != trim_len:
        conserved_positions = []
        for i, char in enumerate(orig_seqs[0]):
            if char != '-' and len(conserved_positions) < trim_len:
                conserved_positions.append(i)

    # Calcular regiones eliminadas
    conserved_set = set(conserved_positions)
    removed_positions = [i for i in range(orig_len) if i not in conserved_set]

    removed_regions = []
    if removed_positions:
        start = removed_positions[0]
        end = start
        for pos in removed_positions[1:]:
            if pos == end + 1:
                end = pos
            else:
                removed_regions.append((start, end + 1))
                start = pos
                end = pos
        removed_regions.append((start, end + 1))

    # Calcular gap frequency para el gráfico
    gap_frequency = []
    for pos in range(orig_len):
        col = [seq[pos] for seq in orig_seqs]
        gap_freq = sum(1 for c in col if c == '-') / len(col)
        gap_frequency.append(gap_freq)

    conserved_count = len(conserved_positions)
    removed_count = len(removed_positions)
    percent_removed = (removed_count / orig_len) * 100 if orig_len > 0 else 0

    print("\n" + "=" * 60)
    print("RESULTS:")
    print("=" * 60)
    print(f"   Conserved positions: {conserved_count}")
    print(f"   Removed positions: {removed_count}")
    print(f"   Total: {conserved_count + removed_count} (should be {orig_len})")
    print(f"   % removed: {percent_removed:.1f}%")
    print(f"   Removed regions: {len(removed_regions)}")

    if conserved_positions:
        print(f"\n   First 20 conserved positions:")
        print(f"   {conserved_positions[:20]}")

    if removed_regions:
        print(f"\n   First 10 removed regions:")
        for i, (start, end) in enumerate(removed_regions[:10]):
            print(f"   {i + 1:2d}. Positions {start:4d}-{end - 1:4d} ({end - start:3d} pos)")

    return {
        'original_length': orig_len,
        'trimmed_length': trim_len,
        'removed_positions': removed_count,
        'percent_removed': percent_removed,
        'conserved_positions': conserved_count,
        'removed_regions': removed_regions,
        'num_removed_regions': len(removed_regions),
        'avg_removed_region_size': np.mean([end - start for start, end in removed_regions]) if removed_regions else 0,
        'conserved_positions_list': conserved_positions,
        'removed_positions_list': removed_positions,
        'gap_frequency': gap_frequency,
        'block_size': block_size,
        'window_size': window_size,
        'entropy': entropy,
        'matrix': matrix,
        'gap_rate': gap_rate
    }


def generate_bmge_comparison_plot(original_aln, trimmed_aln, outdir):
    """
    Genera un gráfico comparativo de BMGE mostrando regiones conservadas y eliminadas
    """
    try:
        original_aln = Path(original_aln)
        trimmed_aln = Path(trimmed_aln)
        outdir = Path(outdir)
        outdir.mkdir(parents=True, exist_ok=True)

        print(f"   Generating BMGE plot...")
        print(f"   Original: {original_aln}")
        print(f"   Trimmed: {trimmed_aln}")

        if not original_aln.exists():
            print(f"   ❌ Original alignment not found: {original_aln}")
            return None

        if not trimmed_aln.exists():
            print(f"   ❌ Trimmed alignment not found: {trimmed_aln}")
            return None

        # Cargar alineamientos
        orig = AlignIO.read(original_aln, "fasta")
        trim = AlignIO.read(trimmed_aln, "fasta")

        orig_seqs = [str(record.seq).upper() for record in orig]
        trim_seqs = [str(record.seq).upper() for record in trim]

        orig_len = len(orig_seqs[0])
        trim_len = len(trim_seqs[0])

        print(f"   Original length: {orig_len}")
        print(f"   Trimmed length: {trim_len}")

        # Obtener stats de comparación
        stats = compare_bmge_trimming(original_aln, trimmed_aln, verbose=False)

        # Crear figura
        fig, axes = plt.subplots(3, 1, figsize=(14, 10))
        fig.suptitle('BMGE Trimming Analysis', fontsize=14, fontweight='bold')

        # 1. Estado de cada posición (conservada/eliminada)
        ax1 = axes[0]
        status = np.zeros(orig_len)
        for start, end in stats['removed_regions']:
            if start < len(status) and end <= len(status):
                status[start:end] = 1

        colors = ['#2ecc71' if s == 0 else '#e74c3c' for s in status]
        ax1.bar(range(orig_len), [1] * orig_len, color=colors, alpha=0.8, width=1.0)
        ax1.set_xlabel('Position in alignment')
        ax1.set_ylabel('Status')
        ax1.set_title(f'BMGE Trimming: {stats["conserved_positions"]} conserved, {stats["removed_positions"]} removed')
        ax1.set_yticks([])
        ax1.set_ylim(0, 1.1)
        ax1.set_xlim(0, orig_len)

        legend_elements = [
            Patch(facecolor='#2ecc71', alpha=0.8, label=f'Conserved ({stats["conserved_positions"]} pos)'),
            Patch(facecolor='#e74c3c', alpha=0.8, label=f'Removed ({stats["removed_positions"]} pos)')
        ]
        ax1.legend(handles=legend_elements, loc='upper right')
        ax1.grid(True, alpha=0.3, axis='x')

        # 2. Cobertura del alineamiento
        ax2 = axes[1]

        # Usar gap_frequency del stats
        if 'gap_frequency' in stats and stats['gap_frequency']:
            coverage = 1 - np.array(stats['gap_frequency'])
        else:
            # Calcular cobertura manualmente
            gap_frequency = []
            for pos in range(orig_len):
                col = [seq[pos] for seq in orig_seqs]
                gap_freq = sum(1 for c in col if c == '-') / len(col)
                gap_frequency.append(gap_freq)
            coverage = 1 - np.array(gap_frequency)

        ax2.fill_between(range(orig_len), 0, coverage, alpha=0.5, color='lightblue', label='Coverage')
        ax2.plot(range(orig_len), coverage, 'b-', linewidth=1, alpha=0.7)

        # Marcar regiones eliminadas
        for start, end in stats['removed_regions']:
            if end - start > 5:
                ax2.axvspan(start, end, alpha=0.3, color='red',
                            label='Removed by BMGE' if start == stats['removed_regions'][0][0] else '')

        ax2.set_xlabel('Position in alignment')
        ax2.set_ylabel('Coverage (proportion)')
        ax2.set_title('Alignment coverage and BMGE trimmed regions')
        ax2.set_ylim(0, 1.1)
        ax2.axhline(y=0.5, color='red', linestyle='--', alpha=0.5, label='50% coverage')
        ax2.legend(loc='upper right')
        ax2.grid(True, alpha=0.3)
        ax2.set_xlim(0, orig_len)

        # 3. Resumen estadístico
        ax3 = axes[2]
        ax3.axis('off')

        stats_text = f"""
BMGE TRIMMING SUMMARY
─────────────────────────────────────────────

Original length:        {orig_len} positions
Trimmed length:         {trim_len} positions
─────────────────────────────────────────────
Conserved positions:    {stats['conserved_positions']} ({100 - stats['percent_removed']:.1f}%)
Removed positions:      {stats['removed_positions']} ({stats['percent_removed']:.1f}%)
─────────────────────────────────────────────
Removed regions:        {stats['num_removed_regions']}
Average region size:    {stats['avg_removed_region_size']:.1f} positions

BMGE Parameters:
  Block Size (-b):      {stats.get('block_size', 'N/A')}
  Window Size (-w):     {stats.get('window_size', 'N/A')}
  Entropy (-e):         {stats.get('entropy', 'N/A')}
  Matrix (-m):          {stats.get('matrix', 'N/A')}
  Gap Rate (-g):        {stats.get('gap_rate', 'N/A')}
        """

        ax3.text(0.1, 0.5, stats_text, transform=ax3.transAxes,
                 fontsize=10, verticalalignment='center', fontfamily='monospace',
                 bbox=dict(boxstyle='round', facecolor='#f8f9fa', alpha=0.8))

        plt.tight_layout()

        # Guardar figura
        plot_file = outdir / "bmge_comparison.png"
        plt.savefig(plot_file, dpi=200, bbox_inches='tight')
        plt.close()

        print(f"   ✅ BMGE plot saved: {plot_file}")
        return plot_file

    except Exception as e:
        print(f"   ❌ Error generating BMGE plot: {e}")
        traceback.print_exc()
        return None


def generate_alignment_qc_report(alignment_file, bmge_file, outdir):
    """Genera reporte completo de QC del alineamiento con comparación BMGE"""
    # Esta función puede implementarse según necesidad
    pass