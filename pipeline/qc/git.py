# deploy_github.py
"""
Script completo para preparar y subir Treenity a GitHub
Ejecutar: python deploy_github.py
"""
import os
import shutil
import subprocess
from pathlib import Path
import json
from datetime import datetime

# ===== CONFIGURACIÓN =====
PROJECT_NAME = "Treenity"
GITHUB_USERNAME = "JuliP33"  # CAMBIAR POR TU USUARIO
SOURCE_DIR = Path(r"F:\phylo_pipeline")
GITHUB_DIR = Path(r"F:\treenity_github")
REPO_URL = f"https://github.com/JuliP33/Treenity.git"

# Archivos a copiar desde el proyecto original
FILES_TO_COPY = [
    "pipeline_GUI.py",
    "config.py",
    "citations.py",
    "requirements.txt",
]

DIRS_TO_COPY = [
    "pipeline",
    "optimization",
]

# Archivos que NO se copian (se crean nuevos)
FILES_TO_CREATE = [
    "README.md",
    "LICENSE",
    ".gitignore",
    "setup.py",
]


# ===== FUNCIONES =====

def print_header(text):
    """Imprime un encabezado bonito"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def clean_directory(dir_path):
    """Elimina y recrea un directorio"""
    if dir_path.exists():
        print(f"🗑️  Eliminando: {dir_path}")
        shutil.rmtree(dir_path)
    dir_path.mkdir(parents=True)
    print(f"✅ Creado: {dir_path}")


def copy_files():
    """Copia los archivos necesarios"""
    print_header("📁 COPIANDO ARCHIVOS")

    for f in FILES_TO_COPY:
        src = SOURCE_DIR / f
        dst = GITHUB_DIR / f
        if src.exists():
            shutil.copy2(src, dst)
            print(f"   ✅ {f}")
        else:
            print(f"   ⚠️  {f} no encontrado (se creará)")


def copy_dirs():
    """Copia los directorios de código"""
    print_header("📁 COPIANDO DIRECTORIOS")

    for d in DIRS_TO_COPY:
        src = SOURCE_DIR / d
        dst = GITHUB_DIR / d
        if src.exists():
            # Copiar ignorando archivos .pyc y __pycache__
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns('*.pyc', '__pycache__', '*.pyo'))
            print(f"   ✅ {d}/")

            # Verificar que tiene __init__.py
            init_file = dst / "__init__.py"
            if not init_file.exists():
                init_file.touch()
                print(f"      ✅ {d}/__init__.py creado")
        else:
            print(f"   ⚠️  {d} no encontrado")


def create_readme():
    """Crea README.md"""
    print_header("📄 CREANDO README.md")

    lines = []
    lines.append("# 🌳 Treenity")
    lines.append("")
    lines.append("**Treenity** is a user-friendly GUI application for phylogenetic analysis of protein sequences.")
    lines.append("")
    lines.append("*Treenity = Tree + Trinity (integrates 3 tools: MAFFT + BMGE + IQ-TREE)*")
    lines.append("")
    lines.append("## ✨ Features")
    lines.append("")
    lines.append("- 🧬 **Simple Mode**: Run a single BMGE configuration")
    lines.append("- 🔬 **Optimization Mode**: Test multiple BMGE parameters automatically")
    lines.append("- 📊 **BMGE Plots**: Visualize conserved vs removed regions")
    lines.append("- 📈 **QC Reports**: Generate HTML reports with statistics")
    lines.append("- 🖥️ **GUI Interface**: Easy to use, no command line needed")
    lines.append("")
    lines.append("## 🚀 Installation")
    lines.append("")
    lines.append("### Option 1: Download the installer")
    lines.append("Download from the [Releases](https://github.com/{GITHUB_USERNAME}/{PROJECT_NAME}/releases) page.")
    lines.append("")
    lines.append("### Option 2: Run from source")
    lines.append("```bash")
    lines.append("git clone https://github.com/{GITHUB_USERNAME}/{PROJECT_NAME}.git")
    lines.append("cd {PROJECT_NAME}")
    lines.append("pip install -r requirements.txt")
    lines.append("python pipeline_GUI.py")
    lines.append("```")
    lines.append("")
    lines.append("## 📊 BMGE Parameters")
    lines.append("")
    lines.append("| Parameter | Flag | Description | Default | Range |")
    lines.append("|-----------|------|-------------|---------|-------|")
    lines.append("| Block Size | `-b` | Minimum conserved block width | 5 | 1-20 |")
    lines.append("| Window Size | `-w` | Sliding window size | 3 | 1-10 |")
    lines.append("| Entropy | `-e` | Maximum entropy threshold | 0.5 | 0.1-1.0 |")
    lines.append("| Matrix | `-m` | BLOSUM matrix | BLOSUM62 | BLOSUM30-95 |")
    lines.append("| Gap Rate | `-g` | Maximum gap rate | 0.5 | 0.1-1.0 |")
    lines.append("")
    lines.append("## 📁 Output Files")
    lines.append("")
    lines.append("```")
    lines.append("output/")
    lines.append("├── alignment.fasta          # MAFFT alignment")
    lines.append("├── alignment_bmge.fasta     # BMGE trimmed alignment")
    lines.append("├── iqtree.treefile          # Phylogenetic tree")
    lines.append("├── qc_phylo_report.html     # QC report")
    lines.append("└── bmge_comparison.png      # BMGE visualization")
    lines.append("```")
    lines.append("")
    lines.append("## 📚 Citation")
    lines.append("")
    lines.append("Please cite the following tools when using Treenity:")
    lines.append("")
    lines.append("- **MAFFT**: Katoh, K., & Standley, D. M. (2013). *Molecular biology and evolution*, 30(4), 772-780.")
    lines.append("- **BMGE**: Criscuolo, A., & Gribaldo, S. (2010). *BMC evolutionary biology*, 10(1), 210.")
    lines.append("- **IQ-TREE**: Nguyen, L. T., et al. (2015). *Molecular biology and evolution*, 32(1), 268-274.")
    lines.append("")
    lines.append("## 👩‍💻 Author")
    lines.append("")
    lines.append("**Julieta Petrich** - juli.petrich@gmail.com")
    lines.append("")
    lines.append("## 📄 License")
    lines.append("")
    lines.append("This project is licensed under the MIT License - see the LICENSE file for details.")

    content = "\n".join(lines)
    content = content.replace("{GITHUB_USERNAME}", GITHUB_USERNAME)
    content = content.replace("{PROJECT_NAME}", PROJECT_NAME)

    with open(GITHUB_DIR / "README.md", 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ README.md creado")


def create_license():
    """Crea LICENSE"""
    print_header("📄 CREANDO LICENSE")

    content = """MIT License

Copyright (c) 2026 Julieta Petrich (juli.petrich@gmail.com)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

    with open(GITHUB_DIR / "LICENSE", 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ LICENSE creado")


def create_gitignore():
    """Crea .gitignore"""
    print_header("📄 CREANDO .gitignore")

    content = """# Python
__pycache__/
*.py[cod]
*.so
.Python
*.pyo

# Build
build/
dist/
*.spec

# Virtual environments
venv/
env/
.venv/
ENV/

# IDE
.idea/
.vscode/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
desktop.ini

# Project specific
*.fasta
*.fa
*.treefile
*.ckp.gz
*.log
*.tmp
*.temp

# Output directories
output/
results/
data/

# Tools (not included in repo)
tools/
*.exe
*.jar
*.msi
*.dmg

# Installer
installer/
*.iso
"""

    with open(GITHUB_DIR / ".gitignore", 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ .gitignore creado")


def create_requirements():
    """Crea requirements.txt si no existe"""
    print_header("📄 CREANDO requirements.txt")

    content = """biopython>=1.79
numpy>=1.21.0
matplotlib>=3.5.0
pandas>=1.3.0
pillow>=9.0.0
"""

    req_file = GITHUB_DIR / "requirements.txt"
    if not req_file.exists():
        with open(req_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print("✅ requirements.txt creado")
    else:
        print("✅ requirements.txt ya existe")


def create_setup_py():
    """Crea setup.py (opcional)"""
    print_header("📄 CREANDO setup.py")

    content = f"""from setuptools import setup, find_packages

setup(
    name="treenity",
    version="1.0.0",
    author="Julieta Petrich",
    author_email="juli.petrich@gmail.com",
    description="Treenity - Phylogenetic Pipeline for Protein Sequences",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/{GITHUB_USERNAME}/treenity",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Microsoft :: Windows",
    ],
    python_requires=">=3.8",
    install_requires=[
        "biopython>=1.79",
        "numpy>=1.21.0",
        "matplotlib>=3.5.0",
        "pandas>=1.3.0",
        "pillow>=9.0.0",
    ],
    entry_points={{
        "console_scripts": [
            "treenity=treenity_GUI:main",
        ],
    }},
)
"""

    with open(GITHUB_DIR / "setup.py", 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ setup.py creado")


def init_git():
    """Inicializa el repositorio git"""
    print_header("🔧 INICIALIZANDO GIT")

    os.chdir(GITHUB_DIR)

    # git init
    subprocess.run(["git", "init"], check=True)
    print("✅ git init")

    # git add .
    subprocess.run(["git", "add", "."], check=True)
    print("✅ git add .")

    # git commit
    subprocess.run(["git", "commit", "-m", "Treenity v1.0 - Phylogenetic Pipeline"], check=True)
    print("✅ git commit")


def push_to_github():
    """Sube a GitHub"""
    print_header("🚀 SUBIENDO A GITHUB")

    os.chdir(GITHUB_DIR)

    print("\n⚠️  IMPORTANTE:")
    print(f"   1. Ve a: https://github.com/new")
    print(f"   2. Crea un repositorio llamado: {PROJECT_NAME}")
    print(f"   3. NO marques 'Initialize this repository with a README'")
    print("\n   Presiona ENTER cuando hayas creado el repositorio...")
    input()

    try:
        subprocess.run(["git", "remote", "add", "origin", REPO_URL], check=True)
        print(f"✅ git remote add origin {REPO_URL}")
    except:
        print("⚠️  El remote ya existe, actualizando...")
        subprocess.run(["git", "remote", "set-url", "origin", REPO_URL], check=True)

    try:
        subprocess.run(["git", "branch", "-M", "main"], check=True)
        subprocess.run(["git", "push", "-u", "origin", "main"], check=True)
        print("✅ git push completado!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error al pushear: {e}")
        print("\n📌 Si el error es 'failed to push some refs', ejecuta:")
        print(f"   git push -u origin main --force")


def show_summary():
    """Muestra un resumen final"""
    print_header("✅ PROCESO COMPLETADO")

    print(f"\n📁 Carpeta preparada: {GITHUB_DIR}")

    # Calcular tamaño
    total_size = sum(f.stat().st_size for f in GITHUB_DIR.rglob('*') if f.is_file()) / 1024
    print(f"📦 Tamaño: {total_size:.1f} KB")

    total_files = len(list(GITHUB_DIR.rglob('*')))
    print(f"📄 Archivos: {total_files}")

    print("\n🔗 SIGUIENTES PASOS:")
    print(f"   1. Ve a: https://github.com/{GITHUB_USERNAME}/{PROJECT_NAME}")
    print("   2. Crea un Release con el instalador")
    print(f"   3. Sube: {SOURCE_DIR / 'installer' / 'Treenity_Setup_v1.0.exe'}")
    print("\n📝 Comandos para Releases:")
    print("   - Tag: v1.0")
    print("   - Title: Treenity v1.0")
    print("   - Description: First stable release of Treenity")

    print("\n🌳 ¡Treenity está listo para compartir!")


def main():
    """Función principal"""
    print_header("🚀 DEPLOY TREENITY A GITHUB")
    print(f"📁 Origen: {SOURCE_DIR}")
    print(f"📁 Destino: {GITHUB_DIR}")
    print(f"📁 Repositorio: {PROJECT_NAME}")

    # 1. Limpiar directorio
    clean_directory(GITHUB_DIR)

    # 2. Copiar archivos
    copy_files()
    copy_dirs()

    # 3. Crear archivos nuevos
    create_readme()
    create_license()
    create_gitignore()
    create_requirements()
    create_setup_py()

    # 4. Inicializar git
    init_git()

    # 5. Subir a GitHub
    push_to_github()

    # 6. Mostrar resumen
    show_summary()


if __name__ == "__main__":
    main()