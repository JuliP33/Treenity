# 🌳 Treenity

**Treenity** is a user-friendly GUI application for phylogenetic analysis of protein sequences.

*Treenity = Tree + Trinity (integrates 3 tools: MAFFT + BMGE + IQ-TREE)*

## ✨ Features

- 🧬 **Simple Mode**: Run a single BMGE configuration
- 🔬 **Optimization Mode**: Test multiple BMGE parameters automatically
- 📊 **BMGE Plots**: Visualize conserved vs removed regions
- 📈 **QC Reports**: Generate HTML reports with statistics
- 🖥️ **GUI Interface**: Easy to use, no command line needed

## 🚀 Installation

### Option 1: Download the installer
Download from the [Releases](https://github.com/JuliP33/Treenity/releases) page.

### Option 2: Run from source
```bash
git clone https://github.com/JuliP33/Treenity.git
cd Treenity
pip install -r requirements.txt
python pipeline_GUI.py
```

## 📊 BMGE Parameters

| Parameter | Flag | Description | Default | Range |
|-----------|------|-------------|---------|-------|
| Block Size | `-b` | Minimum conserved block width | 5 | 1-20 |
| Window Size | `-w` | Sliding window size | 3 | 1-10 |
| Entropy | `-e` | Maximum entropy threshold | 0.5 | 0.1-1.0 |
| Matrix | `-m` | BLOSUM matrix | BLOSUM62 | BLOSUM30-95 |
| Gap Rate | `-g` | Maximum gap rate | 0.5 | 0.1-1.0 |

## 📁 Output Files

```
output/
├── alignment.fasta          # MAFFT alignment
├── alignment_bmge.fasta     # BMGE trimmed alignment
├── iqtree.treefile          # Phylogenetic tree
├── qc_phylo_report.html     # QC report
└── bmge_comparison.png      # BMGE visualization
```

## 📚 Citation

Please cite the following tools when using Treenity:

- **MAFFT**: Katoh, K., & Standley, D. M. (2013). *Molecular biology and evolution*, 30(4), 772-780.
- **BMGE**: Criscuolo, A., & Gribaldo, S. (2010). *BMC evolutionary biology*, 10(1), 210.
- **IQ-TREE**: Nguyen, L. T., et al. (2015). *Molecular biology and evolution*, 32(1), 268-274.

## 👩‍💻 Author

**Julieta Petrich** - juli.petrich@gmail.com

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.