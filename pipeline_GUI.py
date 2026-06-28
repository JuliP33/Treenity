# pipeline_gui.py - Sin filtros (optimization mode)
import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, scrolledtext
import threading
import json
import os
import time

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


class PipelineGUI:
    def __init__(self, root):
        self.root = root
        root.title("Treenity - Phylogenetic Pipeline")
        root.geometry("850x700")
        root.resizable(False, False)

        try:
            icon_path = Path(__file__).parent / "pipeline.ico"
            if icon_path.exists():
                root.iconbitmap(str(icon_path))
        except:
            pass

        # Variables - Simple mode
        self.fasta_var = tk.StringVar()
        self.outdir_var = tk.StringVar()

        self.bmge_block_var = tk.StringVar(value="5")
        self.bmge_window_var = tk.StringVar(value="3")
        self.bmge_entropy_var = tk.StringVar(value="0.5")
        self.bmge_matrix_var = tk.StringVar(value="BLOSUM62")
        self.bmge_gap_var = tk.StringVar(value="0.5")
        self.bootstrap_var = tk.StringVar(value="1000")
        self.mode_var = tk.StringVar(value="simple")
        self.status_var = tk.StringVar(value="Ready")

        # Optimization variables (without filters)
        self.top_n_var = tk.StringVar(value="5")
        self.test_block_sizes_var = tk.StringVar(value="3,5,7,10")
        self.test_window_sizes_var = tk.StringVar(value="1,3,5,7")
        self.test_entropy_var = tk.StringVar(value="0.3,0.5,0.7")
        self.test_matrices_var = tk.StringVar(value="BLOSUM45,BLOSUM62,BLOSUM80")
        self.test_gap_rates_var = tk.StringVar(value="0.3,0.5,0.7")
        self.run_iqtree_opt_var = tk.BooleanVar(value=True)

        self.create_widgets()
        self.status_var.set("Ready")
        self.root.update()

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill='both', expand=True)

        # Title
        title = ttk.Label(main_frame, text="Treenity - Phylogenetic Pipeline",
                          font=('Arial', 18, 'bold'))
        title.pack(pady=(0, 15))

        # ===== INPUT FILES =====
        files_frame = ttk.LabelFrame(main_frame, text="Input Files", padding="10")
        files_frame.pack(fill='x', pady=5)

        fasta_frame = ttk.Frame(files_frame)
        fasta_frame.pack(fill='x', pady=2)
        ttk.Label(fasta_frame, text="FASTA File:", width=15).pack(side='left')
        ttk.Entry(fasta_frame, textvariable=self.fasta_var, width=45).pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(fasta_frame, text="Browse", command=self.browse_fasta).pack(side='right')

        out_frame = ttk.Frame(files_frame)
        out_frame.pack(fill='x', pady=2)
        ttk.Label(out_frame, text="Output Dir:", width=15).pack(side='left')
        ttk.Entry(out_frame, textvariable=self.outdir_var, width=45).pack(side='left', fill='x', expand=True, padx=5)
        ttk.Button(out_frame, text="Browse", command=self.browse_outdir).pack(side='right')

        # ===== MODE SELECTION =====
        mode_frame = ttk.LabelFrame(main_frame, text="Pipeline Mode", padding="10")
        mode_frame.pack(fill='x', pady=5)

        mode_inner = ttk.Frame(mode_frame)
        mode_inner.pack(fill='x')

        ttk.Radiobutton(mode_inner, text="Simple (single BMGE config)",
                        variable=self.mode_var, value="simple",
                        command=self.toggle_mode).pack(side='left', padx=5)
        ttk.Radiobutton(mode_inner, text="Optimization (tests multiple configs)",
                        variable=self.mode_var, value="optimize",
                        command=self.toggle_mode).pack(side='left', padx=20)

        ttk.Label(mode_inner, text="Bootstrap:", font=('Arial', 9)).pack(side='left', padx=(20, 5))
        ttk.Entry(mode_inner, textvariable=self.bootstrap_var, width=8).pack(side='left')
        ttk.Label(mode_inner, text="(10-1000+, default 1000)", font=('Arial', 8)).pack(side='left', padx=5)

        # ===== BMGE PARAMETERS (SIMPLE MODE) =====
        self.bmge_frame = ttk.LabelFrame(main_frame, text="BMGE Parameters", padding="10")

        row1 = ttk.Frame(self.bmge_frame)
        row1.pack(fill='x', pady=2)
        ttk.Label(row1, text="Block Size (-b):", width=15).pack(side='left')
        ttk.Entry(row1, textvariable=self.bmge_block_var, width=10).pack(side='left', padx=5)
        ttk.Label(row1, text="(3-10, default 5)").pack(side='left', padx=10)
        ttk.Label(row1, text="Window Size (-w):", width=15).pack(side='left', padx=(20, 0))
        ttk.Entry(row1, textvariable=self.bmge_window_var, width=10).pack(side='left', padx=5)
        ttk.Label(row1, text="(1-10, default 3)").pack(side='left')

        row2 = ttk.Frame(self.bmge_frame)
        row2.pack(fill='x', pady=2)
        ttk.Label(row2, text="Entropy (-e):", width=15).pack(side='left')
        ttk.Entry(row2, textvariable=self.bmge_entropy_var, width=10).pack(side='left', padx=5)
        ttk.Label(row2, text="(0.1-1.0, default 0.5)").pack(side='left', padx=10)
        ttk.Label(row2, text="Gap Rate (-g):", width=15).pack(side='left', padx=(20, 0))
        ttk.Entry(row2, textvariable=self.bmge_gap_var, width=10).pack(side='left', padx=5)
        ttk.Label(row2, text="(0.1-1.0, default 0.5)").pack(side='left')

        row3 = ttk.Frame(self.bmge_frame)
        row3.pack(fill='x', pady=2)
        ttk.Label(row3, text="Matrix (-m):", width=15).pack(side='left')
        matrix_combo = ttk.Combobox(row3, textvariable=self.bmge_matrix_var, width=15)
        matrix_combo['values'] = ('BLOSUM30', 'BLOSUM35', 'BLOSUM40', 'BLOSUM45', 'BLOSUM50',
                                  'BLOSUM55', 'BLOSUM60', 'BLOSUM62', 'BLOSUM65',
                                  'BLOSUM70', 'BLOSUM75', 'BLOSUM80', 'BLOSUM85',
                                  'BLOSUM90', 'BLOSUM95')
        matrix_combo.pack(side='left', padx=5)
        ttk.Label(row3, text="(default BLOSUM62)").pack(side='left')

        self.bmge_frame.pack(fill='x', pady=5)

        # ===== OPTIMIZATION PARAMETERS =====
        self.opt_frame = ttk.LabelFrame(main_frame, text="Optimization Parameters", padding="10")

        # Selection criteria - only Top N
        select_frame = ttk.LabelFrame(self.opt_frame, text="Selection", padding="5")
        select_frame.pack(fill='x', pady=2)

        select_inner = ttk.Frame(select_frame)
        select_inner.pack(fill='x', pady=2)
        ttk.Label(select_inner, text="Top N configs:", width=15).pack(side='left')
        ttk.Entry(select_inner, textvariable=self.top_n_var, width=8).pack(side='left', padx=5)
        ttk.Label(select_inner, text="(3-20, selects best by alignment length)").pack(side='left', padx=5)

        # BMGE parameters to test
        params_frame = ttk.LabelFrame(self.opt_frame, text="BMGE Parameters to Test", padding="5")
        params_frame.pack(fill='x', pady=2)

        block_frame = ttk.Frame(params_frame)
        block_frame.pack(fill='x', pady=2)
        ttk.Label(block_frame, text="Block Sizes (-b):", width=15).pack(side='left')
        ttk.Entry(block_frame, textvariable=self.test_block_sizes_var, width=30).pack(side='left', padx=5)
        ttk.Label(block_frame, text="(e.g. 3,5,7,10)").pack(side='left')

        window_frame = ttk.Frame(params_frame)
        window_frame.pack(fill='x', pady=2)
        ttk.Label(window_frame, text="Window Sizes (-w):", width=15).pack(side='left')
        ttk.Entry(window_frame, textvariable=self.test_window_sizes_var, width=30).pack(side='left', padx=5)
        ttk.Label(window_frame, text="(e.g. 1,3,5,7)").pack(side='left')

        entropy_frame = ttk.Frame(params_frame)
        entropy_frame.pack(fill='x', pady=2)
        ttk.Label(entropy_frame, text="Entropy (-e):", width=15).pack(side='left')
        ttk.Entry(entropy_frame, textvariable=self.test_entropy_var, width=30).pack(side='left', padx=5)
        ttk.Label(entropy_frame, text="(e.g. 0.3,0.5,0.7)").pack(side='left')

        matrix_frame = ttk.Frame(params_frame)
        matrix_frame.pack(fill='x', pady=2)
        ttk.Label(matrix_frame, text="Matrices (-m):", width=15).pack(side='left')
        ttk.Entry(matrix_frame, textvariable=self.test_matrices_var, width=30).pack(side='left', padx=5)
        ttk.Label(matrix_frame, text="(e.g. BLOSUM45,BLOSUM62,BLOSUM80)").pack(side='left')

        gap_frame = ttk.Frame(params_frame)
        gap_frame.pack(fill='x', pady=2)
        ttk.Label(gap_frame, text="Gap Rates (-g):", width=15).pack(side='left')
        ttk.Entry(gap_frame, textvariable=self.test_gap_rates_var, width=30).pack(side='left', padx=5)
        ttk.Label(gap_frame, text="(e.g. 0.3,0.5,0.7)").pack(side='left')

        # Advanced options
        adv_frame = ttk.LabelFrame(self.opt_frame, text="Advanced Options", padding="5")
        adv_frame.pack(fill='x', pady=2)

        adv_inner = ttk.Frame(adv_frame)
        adv_inner.pack(fill='x', pady=2)

        ttk.Checkbutton(adv_inner, text="Run IQ-TREE on selected configs",
                        variable=self.run_iqtree_opt_var).pack(side='left', padx=5)

        ttk.Label(adv_inner, text="Save/Load:", font=('Arial', 9)).pack(side='left', padx=(20, 5))
        ttk.Button(adv_inner, text="Save Config", command=self.save_optimization_config, width=12).pack(side='left', padx=2)
        ttk.Button(adv_inner, text="Load Config", command=self.load_optimization_config, width=12).pack(side='left', padx=2)

        self.opt_frame.pack_forget()

        # ===== RUN BUTTON =====
        self.run_button = ttk.Button(main_frame, text="RUN PIPELINE",
                                     command=self.run_pipeline, width=30)
        self.run_button.pack(pady=15)

        # ===== STATUS =====
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill='x', pady=5)
        ttk.Label(status_frame, text="Status:").pack(side='left')
        ttk.Label(status_frame, textvariable=self.status_var, foreground="blue").pack(side='left', padx=5)

        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill='x', pady=5)

        # ===== FOOTER =====
        footer_frame = ttk.Frame(main_frame)
        footer_frame.pack(side='bottom', fill='x', pady=10)

        left_frame = ttk.Frame(footer_frame)
        left_frame.pack(side='left')

        dev_label = ttk.Label(left_frame, text="Developed by: Julieta Petrich",
                              font=('Arial', 8), foreground='gray')
        dev_label.pack(side='left')

        email_label = ttk.Label(left_frame, text="juli.petrich@gmail.com",
                                font=('Arial', 8), foreground='#3498db')
        email_label.pack(side='left', padx=(5, 0))

        ttk.Separator(footer_frame, orient='vertical').pack(side='left', padx=10, fill='y')

        version_label = ttk.Label(footer_frame, text="v1.0 | Powered by MAFFT, BMGE, IQ-TREE",
                                  font=('Arial', 8), foreground='gray')
        version_label.pack(side='left')

        references_btn = ttk.Button(footer_frame, text="References",
                                    command=self.show_references, width=12)
        references_btn.pack(side='right')

    def toggle_mode(self):
        mode = self.mode_var.get()
        if mode == "simple":
            self.bmge_frame.pack(fill='x', pady=5, before=self.run_button)
            self.opt_frame.pack_forget()
        else:
            self.opt_frame.pack(fill='x', pady=5, before=self.run_button)
            self.bmge_frame.pack_forget()

    def parse_comma_list(self, text):
        if not text:
            return []
        items = [x.strip() for x in text.split(',') if x.strip()]
        result = []
        for item in items:
            try:
                if '.' in item:
                    result.append(float(item))
                else:
                    result.append(int(item))
            except ValueError:
                result.append(item)
        return result

    def generate_configs_from_params(self):
        block_sizes = self.parse_comma_list(self.test_block_sizes_var.get())
        window_sizes = self.parse_comma_list(self.test_window_sizes_var.get())
        entropy_values = self.parse_comma_list(self.test_entropy_var.get())
        matrices = self.parse_comma_list(self.test_matrices_var.get())
        gap_rates = self.parse_comma_list(self.test_gap_rates_var.get())

        configs = []
        for b in (block_sizes if block_sizes else [5]):
            for w in (window_sizes if window_sizes else [3]):
                for e in (entropy_values if entropy_values else [0.5]):
                    for m in (matrices if matrices else ['BLOSUM62']):
                        for g in (gap_rates if gap_rates else [0.5]):
                            configs.append({
                                'block_size': b,
                                'window_size': w,
                                'entropy': e,
                                'matrix': str(m),
                                'gap_rate': float(g)
                            })
        return configs

    def save_optimization_config(self):
        config = {
            'top_n': int(self.top_n_var.get()),
            'test_block_sizes': self.test_block_sizes_var.get(),
            'test_window_sizes': self.test_window_sizes_var.get(),
            'test_entropy': self.test_entropy_var.get(),
            'test_matrices': self.test_matrices_var.get(),
            'test_gap_rates': self.test_gap_rates_var.get(),
            'run_iqtree': self.run_iqtree_opt_var.get()
        }

        filename = filedialog.asksaveasfilename(
            title="Save Optimization Config",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if filename:
            with open(filename, 'w') as f:
                json.dump(config, f, indent=2)
            messagebox.showinfo("Saved", f"Configuration saved to:\n{filename}")

    def load_optimization_config(self):
        filename = filedialog.askopenfilename(
            title="Load Optimization Config",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'r') as f:
                    config = json.load(f)

                self.top_n_var.set(str(config.get('top_n', 5)))
                self.test_block_sizes_var.set(config.get('test_block_sizes', '3,5,7,10'))
                self.test_window_sizes_var.set(config.get('test_window_sizes', '1,3,5,7'))
                self.test_entropy_var.set(config.get('test_entropy', '0.3,0.5,0.7'))
                self.test_matrices_var.set(config.get('test_matrices', 'BLOSUM45,BLOSUM62,BLOSUM80'))
                self.test_gap_rates_var.set(config.get('test_gap_rates', '0.3,0.5,0.7'))
                self.run_iqtree_opt_var.set(config.get('run_iqtree', True))

                messagebox.showinfo("Loaded", f"Configuration loaded from:\n{filename}")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to load config:\n{e}")

    def browse_fasta(self):
        filename = filedialog.askopenfilename(
            title="Select FASTA file",
            filetypes=[("FASTA files", "*.fa *.fasta *.fna"), ("All files", "*.*")]
        )
        if filename:
            self.fasta_var.set(str(Path(filename)))
            if not self.outdir_var.get():
                self.outdir_var.set(str(Path(filename).parent / "output"))

    def browse_outdir(self):
        directory = filedialog.askdirectory(title="Select output directory")
        if directory:
            self.outdir_var.set(str(Path(directory)))

    def run_pipeline(self):
        fasta = self.fasta_var.get().strip()
        if not fasta:
            messagebox.showerror("Error", "Please select a FASTA file")
            return

        fasta_path = Path(fasta)
        if not fasta_path.exists():
            messagebox.showerror("Error", f"FASTA file not found:\n{fasta}")
            return

        outdir = self.outdir_var.get().strip()
        if not outdir:
            messagebox.showerror("Error", "Please select an output directory")
            return

        try:
            bootstrap = int(self.bootstrap_var.get())
            if bootstrap < 10:
                messagebox.showerror("Error", "Bootstrap must be at least 10")
                return
            if bootstrap < 1000:
                if not messagebox.askyesno(
                        "Low Bootstrap",
                        f"Bootstrap = {bootstrap} is below 1000.\n\n"
                        "IQ-TREE requires bootstrap >= 1000.\n"
                        "The pipeline will run WITHOUT bootstrap (quick mode).\n\n"
                        "This is only for testing. For reliable results use 1000.\n\n"
                        "Continue?"
                ):
                    return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number for bootstrap")
            return

        mode = self.mode_var.get()

        if mode == "simple":
            try:
                block_size = int(self.bmge_block_var.get())
                window_size = int(self.bmge_window_var.get())
                entropy = float(self.bmge_entropy_var.get())
                gap_rate = float(self.bmge_gap_var.get())

                if block_size < 1 or block_size > 20:
                    messagebox.showerror("Error", "Block size must be between 1 and 20")
                    return
                if window_size < 1 or window_size > 20:
                    messagebox.showerror("Error", "Window size must be between 1 and 20")
                    return
                if entropy < 0.1 or entropy > 1.0:
                    messagebox.showerror("Error", "Entropy must be between 0.1 and 1.0")
                    return
                if gap_rate < 0.1 or gap_rate > 1.0:
                    messagebox.showerror("Error", "Gap rate must be between 0.1 and 1.0")
                    return
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers for all BMGE parameters")
                return

            params = {
                'block_size': block_size,
                'window_size': window_size,
                'entropy': entropy,
                'matrix': self.bmge_matrix_var.get(),
                'gap_rate': gap_rate,
                'bootstrap': bootstrap
            }
        else:
            try:
                top_n = int(self.top_n_var.get())
                if top_n < 1 or top_n > 50:
                    messagebox.showerror("Error", "Top N must be between 1 and 50")
                    return
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid number for Top N")
                return

            configs = self.generate_configs_from_params()

            if not configs:
                messagebox.showerror("Error", "No configurations generated. Please check your parameters.")
                return

            if not messagebox.askyesno("Confirm",
                                       f"Optimization will test {len(configs)} configurations.\n\n"
                                       f"Top N: {top_n}\n\n"
                                       f"Continue?"):
                return

            params = {
                'configs': configs,
                'top_n': top_n,
                'bootstrap': bootstrap,
                'run_iqtree': self.run_iqtree_opt_var.get()
            }

        self.run_button.config(state='disabled')
        self.status_var.set("Running...")
        self.progress.start()

        thread = threading.Thread(target=self._run_pipeline_thread,
                                  args=(str(fasta_path), outdir, mode, params))
        thread.daemon = True
        thread.start()

    def _run_pipeline_thread(self, fasta, outdir, mode, params):
        try:
            if mode == "simple":
                from pipeline.run_pipeline import run_pipeline

                def status_callback(message):
                    self.root.after(0, lambda: self.status_var.set(message))

                run_pipeline(
                    fasta=fasta,
                    outdir=outdir,
                    bmge_block=params['block_size'],
                    bmge_window=params['window_size'],
                    bmge_entropy=params['entropy'],
                    bmge_matrix=params['matrix'],
                    bmge_gap=params['gap_rate'],
                    bootstrap=params['bootstrap'],
                    generate_bmge_plot=True,
                    status_callback=status_callback
                )
            else:
                from optimization.run_full_optimization_pipeline import run_full_optimization

                def status_callback(message):
                    self.root.after(0, lambda: self.status_var.set(message))

                self.root.after(0, lambda: self.status_var.set("Running optimization..."))

                result = run_full_optimization(
                    fasta_file=fasta,
                    outdir=outdir,
                    bmge_configs=params['configs'],
                    top_n=params['top_n'],
                    bootstrap=params['bootstrap'],
                    verbose=False,  # <-- Para no imprimir en consola, solo GUI
                    status_callback=status_callback  # <-- Pasar el callback
                )

            self.root.after(0, self._on_success, outdir)

        except Exception as e:
            error_msg = str(e)
            self.root.after(0, self._on_error, error_msg)


    def _on_success(self, outdir):
        self.progress.stop()
        self.status_var.set("Complete!")
        self.run_button.config(state='normal')
        messagebox.showinfo("Success", f"Pipeline completed successfully!\n\nResults saved to:\n{outdir}")

    def _on_error(self, error):
        self.progress.stop()
        self.status_var.set("Error")
        self.run_button.config(state='normal')
        messagebox.showerror("Error", f"Pipeline failed:\n\n{error}")

    def show_references(self):
        ref_window = tk.Toplevel(self.root)
        ref_window.title("References")
        ref_window.geometry("750x650")
        ref_window.resizable(True, True)

        main_frame = ttk.Frame(ref_window, padding="20")
        main_frame.pack(fill='both', expand=True)

        title = ttk.Label(main_frame, text="References",
                          font=('Arial', 14, 'bold'))
        title.pack(pady=(0, 15))

        desc = ttk.Label(main_frame,
                         text="Please cite the following tools when using this pipeline:",
                         font=('Arial', 10))
        desc.pack(pady=(0, 10))

        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill='both', expand=True)

        text_widget = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            font=('Courier New', 10),
            height=25,
            width=80
        )
        text_widget.pack(fill='both', expand=True)

        refs = """REFERENCES
======================================================================

MAFFT
  Katoh, K., & Standley, D. M. (2013). MAFFT multiple sequence alignment 
  software version 7: improvements in performance and usability. 
  Molecular biology and evolution, 30(4), 772-780.
  DOI: 10.1093/molbev/mst010
  URL: https://mafft.cbrc.jp/alignment/software/

BMGE
  Criscuolo, A., & Gribaldo, S. (2010). BMGE (Block Mapping and Gathering 
  with Entropy): a new software for selection of phylogenetic informative 
  regions from multiple sequence alignments. 
  BMC evolutionary biology, 10(1), 210.
  DOI: 10.1186/1471-2148-10-210
  URL: https://www.ibcp.fr/bmge/

IQ-TREE
  Nguyen, L. T., Schmidt, H. A., Von Haeseler, A., & Minh, B. Q. (2015). 
  IQ-TREE: a fast and effective stochastic algorithm for estimating 
  maximum-likelihood phylogenies. 
  Molecular biology and evolution, 32(1), 268-274.
  DOI: 10.1093/molbev/msu300
  URL: http://www.iqtree.org/

======================================================================
If you use this pipeline in your research, please cite the tools above.
======================================================================"""

        text_widget.insert('1.0', refs)
        text_widget.config(state='disabled')

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=10)

        def copy_refs():
            ref_window.clipboard_clear()
            ref_window.clipboard_append(refs)
            messagebox.showinfo("Copied", "References copied to clipboard!")

        ttk.Button(btn_frame, text="Copy to Clipboard",
                   command=copy_refs, width=20).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Close",
                   command=ref_window.destroy, width=15).pack(side='left', padx=5)


if __name__ == "__main__":
    root = tk.Tk()
    app = PipelineGUI(root)
    root.mainloop()