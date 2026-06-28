from Bio import Phylo
import numpy as np

def load_tree(tree_file):
    return Phylo.read(tree_file, "newick")


def branch_length_stats(tree):
    lengths = [clade.branch_length for clade in tree.find_clades()
               if clade.branch_length is not None]

    return {
        "mean_branch": float(np.mean(lengths)),
        "max_branch": float(np.max(lengths)),
        "std_branch": float(np.std(lengths)),
    }


def detect_long_branches(tree, threshold_factor=3):

    lengths = [c.branch_length for c in tree.find_clades()
               if c.branch_length is not None]

    mean = np.mean(lengths)
    std = np.std(lengths)
    cutoff = mean + threshold_factor * std

    long = []

    for c in tree.find_clades():
        if c.branch_length and c.branch_length > cutoff:
            long.append(str(c.name))

    return {
        "cutoff": cutoff,
        "long_branches": long
    }