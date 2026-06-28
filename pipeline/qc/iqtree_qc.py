# pipeline/qc/iqtree_qc.py
import re


def parse_iqtree_log(path):
    """Parse IQ-TREE log file and extract key information"""

    text = open(path).read()

    def find(pattern):
        m = re.search(pattern, text)
        return m.group(1) if m else None

    return {
        "logL": find(r"Log-likelihood of the tree:\s*(-?\d+\.\d+)"),
        "best_model": find(r"Best-fit model:\s*(\S+)"),
        "bootstrap_warning": "very low support" if "0%" in text else "ok"
    }