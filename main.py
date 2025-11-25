#!/usr/bin/env python3
\"\"\"Webmail Sorter GUI - Extract emails and classify by cPanel/Plesk/Roundcube/Horde/Webmail.\"\"\"
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from extractor import extract_emails_from_file, classify_email, find_email_password_pairs
import os, csv

UPLOADED_SAMPLE_PATH = r"/mnt/data/Webmail Sorter.exe"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Webmail Email Sorter - Updated')
        self.geometry('800x520')
        self.path_var = tk.StringVar()
        self.status_var = tk.StringVar(value='Ready.')
        self.create_widgets()

    def create_widgets(self):
        frm = ttk.Frame(self, padding=10)
        frm.pack(fill=tk.BOTH, expand=True)

        top = ttk.Frame(frm)
        top.pack(fill=tk.X, pady=5)
        entry = ttk.Entry(top, textvariable=self.path_var, width=80)
        entry.pack(side=tk.LEFT, padx=(0,5))
        ttk.Button(top, text='Browse File', command=self.browse_file).pack(side=tk.LEFT)
        ttk.Button(top, text='Use Uploaded Sample', command=self.use_sample).pack(side=tk.LEFT, padx=5)

        btns = ttk.Frame(frm)
        btns.pack(fill=tk.X, pady=10)
        ttk.Button(btns, text='Start Sorting', command=self.start_sorting).pack(side=tk.LEFT, padx=(0,10))
        ttk.Button(btns, text='Save Results', command=self.save_results).pack(side=tk.LEFT, padx=(0,10))
        ttk.Button(btns, text='Close', command=self.destroy).pack(side=tk.RIGHT)

        mid = ttk.LabelFrame(frm, text='Results')
        mid.pack(fill=tk.BOTH, expand=True)

        cols = ('email','domain','classification','notes')
        self.tree = ttk.Treeview(mid, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c.capitalize())
            self.tree.column(c, width=180 if c!='notes' else 300, anchor='w')
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        bottom = ttk.Frame(frm)
        bottom.pack(fill=tk.X)
        ttk.Label(bottom, textvariable=self.status_var).pack(side=tk.LEFT)

    def browse_file(self):
        p = filedialog.askopenfilename(title='Select file to scan')
        if p:
            self.path_var.set(p)

    def use_sample(self):
        if os.path.exists(UPLOADED_SAMPLE_PATH):
            self.path_var.set(UPLOADED_SAMPLE_PATH)
            messagebox.showinfo('Sample loaded', f'Set file to: {UPLOADED_SAMPLE_PATH}')
        else:
            messagebox.showwarning('Sample not found', f'Sample path not found: {UPLOADED_SAMPLE_PATH}')

    def start_sorting(self):
        path = self.path_var.get()
        if not path or not os.path.exists(path):
            messagebox.showerror('File missing', 'Please choose a valid file to scan.')
            return
        self.status_var.set('Scanning file...')
        self.update_idletasks()
        try:
            text, emails = extract_emails_from_file(path)
            pairs = find_email_password_pairs(text)
            results = []
            for e in sorted(emails):
                domain = e.split('@')[-1] if '@' in e else ''
                classification, evidence = classify_email(text, e)
                notes = []
                if e in pairs:
                    notes.append('email:password pair')
                if evidence:
                    notes.append(evidence)
                results.append((e, domain, classification, ', '.join(notes)))
        except Exception as ex:
            messagebox.showerror('Error', f'Error scanning file: {ex}')
            self.status_var.set('Error during scan.')
            return

        # Populate tree
        for i in self.tree.get_children():
            self.tree.delete(i)
        for row in results:
            self.tree.insert('', tk.END, values=row)
        self.status_var.set(f'Scan complete. {len(results)} unique emails found.')

    def save_results(self):
        if not self.tree.get_children():
            messagebox.showinfo('No results', 'No results to save. Run Start Sorting first.')
            return
        p = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV','*.csv')])
        if not p:
            return
        with open(p, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['email','domain','classification','notes'])
            for iid in self.tree.get_children():
                writer.writerow(self.tree.item(iid)['values'])
        messagebox.showinfo('Saved', f'Results saved to {p}')

if __name__ == '__main__':
    app = App()
    app.mainloop()
