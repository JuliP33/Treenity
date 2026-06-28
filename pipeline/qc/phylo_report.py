import json
from pathlib import Path

from pipeline.qc.tree_qc import load_tree, branch_length_stats, detect_long_branches
from pipeline.qc.tree_plot import tree_to_base64
from pipeline.qc.iqtree_qc import parse_iqtree_log


def generate_phylo_report(tree_file, iqtree_log, outdir):

    outdir = Path(outdir)

    tree = load_tree(tree_file)

    stats = branch_length_stats(tree)
    long_branches = detect_long_branches(tree)
    iqtree = parse_iqtree_log(iqtree_log)

    tree_img = tree_to_base64(tree_file)

    qc_data = {
        "tree_stats": stats,
        "long_branches": long_branches,
        "iqtree": iqtree
    }

    (outdir / "qc_data.json").write_text(json.dumps(qc_data, indent=2))

    html = f"""
    <html>
    <head>
    <style>
        body {{ font-family: Arial; margin: 30px; }}
        .box {{ margin-bottom: 25px; padding: 15px; border: 1px solid #ddd; }}
        pre {{ background: #f5f5f5; padding: 10px; }}
    </style>
    </head>

    <body>

    <h1>Phylo QC EXTREME Report</h1>

    <div class="box">
        <h2>Tree overview</h2>
        <pre>{stats}</pre>
    </div>

    <div class="box">
        <h2>Long branch detection</h2>
        <pre>{long_branches}</pre>
    </div>

    <div class="box">
        <h2>IQTREE summary</h2>
        <pre>{iqtree}</pre>
    </div>

    <div class="box">
        <h2>Tree visualization</h2>
        <img src="data:image/png;base64,{tree_img}">
    </div>

    </body>
    </html>
    """

    path = outdir / "qc_phylo_report.html"
    path.write_text(html, encoding="utf-8")

    print(f"[PHYLO QC] Report saved: {path}")