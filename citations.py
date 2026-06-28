# citations.py
"""
References and citations for the tools used in this pipeline
"""

CITATIONS = {
    "mafft": {
        "name": "MAFFT",
        "citation": "Katoh, K., & Standley, D. M. (2013). MAFFT multiple sequence alignment software version 7: improvements in performance and usability. Molecular biology and evolution, 30(4), 772-780.",
        "doi": "10.1093/molbev/mst010",
        "url": "https://mafft.cbrc.jp/alignment/software/"
    },
    "bmge": {
        "name": "BMGE",
        "citation": "Criscuolo, A., & Gribaldo, S. (2010). BMGE (Block Mapping and Gathering with Entropy): a new software for selection of phylogenetic informative regions from multiple sequence alignments. BMC evolutionary biology, 10(1), 210.",
        "doi": "10.1186/1471-2148-10-210",
        "url": "https://www.ibcp.fr/bmge/"
    },
    "iqtree": {
        "name": "IQ-TREE",
        "citation": "Nguyen, L. T., Schmidt, H. A., Von Haeseler, A., & Minh, B. Q. (2015). IQ-TREE: a fast and effective stochastic algorithm for estimating maximum-likelihood phylogenies. Molecular biology and evolution, 32(1), 268-274.",
        "doi": "10.1093/molbev/msu300",
        "url": "http://www.iqtree.org/"
    },
    "biopython": {
        "name": "Biopython",
        "citation": "Cock, P. J., Antao, T., Chang, J. T., Chapman, B. A., Cox, C. J., Dalke, A., ... & De Hoon, M. J. (2009). Biopython: freely available Python tools for computational molecular biology and bioinformatics. Bioinformatics, 25(11), 1422-1423.",
        "doi": "10.1093/bioinformatics/btp163",
        "url": "https://biopython.org/"
    }
}

def get_citation(tool_name):
    """Get citation for a specific tool"""
    return CITATIONS.get(tool_name, {})

def get_all_citations():
    """Get all citations as formatted text"""
    text = "REFERENCES\n" + "="*60 + "\n\n"
    for key, info in CITATIONS.items():
        text += f"{info.get('name', key)}\n"
        text += f"  {info.get('citation', 'No citation available')}\n"
        if 'doi' in info:
            text += f"  DOI: {info['doi']}\n"
        if 'url' in info:
            text += f"  URL: {info['url']}\n"
        text += "\n"
    text += "="*60 + "\n"
    text += "If you use this pipeline in your research, please cite the tools above.\n"
    return text

def get_bibtex(tool_name):
    """Get BibTeX entry for a tool"""
    bibtex_entries = {
        "mafft": """@article{katoh2013mafft,
  title={MAFFT multiple sequence alignment software version 7: improvements in performance and usability},
  author={Katoh, Kazutaka and Standley, Daron M},
  journal={Molecular biology and evolution},
  volume={30},
  number={4},
  pages={772--780},
  year={2013},
  publisher={Oxford University Press}
}""",
        "bmge": """@article{criscuolo2010bmge,
  title={BMGE (Block Mapping and Gathering with Entropy): a new software for selection of phylogenetic informative regions from multiple sequence alignments},
  author={Criscuolo, Alexis and Gribaldo, Simonetta},
  journal={BMC evolutionary biology},
  volume={10},
  number={1},
  pages={210},
  year={2010},
  publisher={BioMed Central}
}""",
        "iqtree": """@article{nguyen2015iq,
  title={IQ-TREE: a fast and effective stochastic algorithm for estimating maximum-likelihood phylogenies},
  author={Nguyen, Lam-Tung and Schmidt, Heiko A and Von Haeseler, Arndt and Minh, Bui Quang},
  journal={Molecular biology and evolution},
  volume={32},
  number={1},
  pages={268--274},
  year={2015},
  publisher={Oxford University Press}
}"""
    }
    return bibtex_entries.get(tool_name, "")

if __name__ == "__main__":
    print(get_all_citations())