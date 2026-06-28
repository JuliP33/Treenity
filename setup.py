from setuptools import setup, find_packages

setup(
    name="treenity",
    version="1.0.0",
    author="Julieta Petrich",
    author_email="juli.petrich@gmail.com",
    description="Treenity - Phylogenetic Pipeline for Protein Sequences",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/JuliP33/treenity",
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
    entry_points={
        "console_scripts": [
            "treenity=treenity_GUI:main",
        ],
    },
)
