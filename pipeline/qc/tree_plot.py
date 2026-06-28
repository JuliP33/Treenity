# pipeline/qc/tree_plot.py
import base64
import io
import matplotlib.pyplot as plt
from Bio import Phylo


def tree_to_base64(tree_file):
    """Convert phylogenetic tree to base64 image"""

    tree = Phylo.read(tree_file, "newick")

    fig = plt.figure(figsize=(12, 8))
    ax = fig.add_subplot(1, 1, 1)

    Phylo.draw(tree, axes=ax, do_show=False)

    plt.axis("off")

    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=200)
    buf.seek(0)

    return base64.b64encode(buf.read()).decode("utf-8")