# config.py -
from pathlib import Path
import sys
import os

def get_base_path():
    """Get the project root path"""
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).parent
    else:
        return Path(__file__).resolve().parent

# ===== BASE PATH =====
BASE = get_base_path()
print(f"Project root: {BASE}")

# ===== MAFFT =====

MAFFT_BIN = BASE / "tools" / "mafft" / "mafft.bat"


if not MAFFT_BIN.exists():
    MAFFT_BIN = BASE / "tools" / "mafft" / "mafft.exe"


if not MAFFT_BIN.exists():
    MAFFT_BIN = BASE / "tools" / "mafft" / "usr" / "bin" / "mafft.bat"

if not MAFFT_BIN.exists():
    MAFFT_BIN = BASE / "tools" / "mafft" / "usr" / "bin" / "mafft.exe"

print(f"MAFFT: {MAFFT_BIN} (exists: {MAFFT_BIN.exists()})")

# ===== BMGE =====
BMGE_JAR = BASE / "tools" / "BMGE-main" / "src" / "BMGE.jar"
if not BMGE_JAR.exists():
    BMGE_JAR = BASE / "tools" / "bmge" / "BMGE.jar"
print(f"BMGE: {BMGE_JAR} (exists: {BMGE_JAR.exists()})")

# ===== IQ-TREE =====
IQTREE_BIN = BASE / "tools" / "iqtree" / "iqtree3.exe"
if not IQTREE_BIN.exists():
    IQTREE_BIN = BASE / "tools" / "iqtree" / "iqtree.exe"
print(f"IQTREE: {IQTREE_BIN} (exists: {IQTREE_BIN.exists()})")

def print_tool_paths():
    """Print tool paths for debugging"""
    print("\n" + "="*50)
    print("TOOL PATHS")
    print("="*50)
    print(f"Project root: {BASE}")
    print(f"MAFFT: {MAFFT_BIN} (exists: {MAFFT_BIN.exists()})")
    if MAFFT_BIN.exists():
        print(f"   Size: {MAFFT_BIN.stat().st_size} bytes")
    print(f"BMGE: {BMGE_JAR} (exists: {BMGE_JAR.exists()})")
    print(f"IQTREE: {IQTREE_BIN} (exists: {IQTREE_BIN.exists()})")
    print("="*50)

if __name__ == "__main__":
    print_tool_paths()