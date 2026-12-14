"""Local history viewer. Git operations run off the Tk thread."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
import re
import subprocess
import sqlite3

from .app import open_app, default_data
from .git_intelligence import GitIndex, resolve, format_citation
from .onboarding import dependencies


def import_local(data, name, path, tip):
    store = open_app(data)
    try:
        return GitIndex(store).index(name, path, tip, 200)
    finally:
        store.close()


class Explorer:
    def __init__(self, root, data):
        self.root, self.data = root, data
        self.worker = ThreadPoolExecutor(max_workers=1)
        self.store = open_app(data)
        self.index = GitIndex(self.store)
        root.title('Haxy  /  History explorer')
        root.geometry('1000x620')
        root.minsize(820, 470)
        root.configure(bg='#f1f4fa')
        top = tk.Frame(root, bg='#132841', padx=24, pady=18)
        top.pack(fill='x')
        tk.Label(top, text='Haxy   /   History explorer', font=('Segoe UI',18,'bold'),
                 fg='white', bg='#132841').pack(side='left')
        tk.Label(top, text='OFFLINE   •   LOCAL GIT', fg='#6ce4cb', bg='#132841',
                 font=('Segoe UI',10,'bold')).pack(side='right')
        controls = tk.Frame(root, bg='#f1f4fa')
        controls.pack(fill='x', padx=22, pady=18)
        self.project = ttk.Combobox(controls, state='readonly', width=22)
        self.project.pack(side='left')
        self.project.bind('<<ComboboxSelected>>', lambda _: self.reset())
        self.add = ttk.Button(controls, text='Import folder…', command=self.choose)
        self.add.pack(side='left', padx=10)
        self.query = ttk.Entry(controls, font=('Segoe UI',11))
        self.query.pack(side='left', fill='x', expand=True)
        self.query.bind('<Return>', lambda _: self.search())
        ttk.Button(controls, text='Search', command=self.search).pack(side='left', padx=(8,0))
        self.status = tk.StringVar()
        tk.Label(root, textvariable=self.status, bg='#f1f4fa', fg='#37526d',
                 anchor='w', font=('Segoe UI',10)).pack(fill='x', padx=22, pady=(0,12))
        main = tk.PanedWindow(root, sashwidth=9, bg='#e3e9f2', bd=0)
        main.pack(fill='both', expand=True, padx=22, pady=(0,22))
        self.listing = tk.Listbox(main, font=('Segoe UI',11), width=38, bd=0,
                                  selectbackground='#166c69', activestyle='none', exportselection=False)
        self.listing.bind('<<ListboxSelect>>', lambda _: self.detail())
        main.add(self.listing, minsize=190)
        self.code = tk.Text(main, bg='#122239', fg='#f2f6ff', font=('Consolas',11),
                            wrap='word', padx=20, pady=18, bd=0)
        self.code.tag_configure('header', foreground='#70e0c3', font=('Consolas',11,'bold'))
        main.add(self.code, minsize=340)
        self.refresh()
        root.protocol('WM_DELETE_WINDOW', self.close)
        # A launcher can start Tk hidden. An explicit GUI request must map
        # the window after geometry negotiation, even without Explorer.
        root.update_idletasks()
        if not root.winfo_ismapped():
            root.withdraw()
            root.deiconify()

    def reset(self):
        self.rows = []
        self.listing.delete(0, 'end')
        self.show('Find a change', 'Choose a repository and search for a word in its history.\n\nSelect a result to inspect its snapshot, source lines and original diff.')
        self.status.set('Search indexed history or import a trusted local folder.' if self.project.get()
                        else 'Import a local Git folder to get started. The first import covers up to 200 commits.')

    def refresh(self, name=None):
        names = [r[0] for r in self.store.db.execute('SELECT name FROM git_repos ORDER BY name')]
        self.project['values'] = names
        self.project.set(name or (names[0] if names else ''))
        self.reset()

    def show(self, title, text):
        self.code.configure(state='normal')
        self.code.delete('1.0','end')
        self.code.insert('end',title+'\n\n','header')
        self.code.insert('end',text)
        self.code.configure(state='disabled')

    def choose(self):
        if not dependencies()['Git']:
            return messagebox.showerror('Missing Git','Install Git for Windows and restart Haxy.')
        folder = filedialog.askdirectory(title='Select a trusted local checkout')
        if not folder:
            return
        path = Path(folder)
        if path.drive.startswith('\\\\') or not (path/'.git').exists():
            return messagebox.showerror('Choose a local checkout','Select the folder containing .git.')
        try:
            tip = resolve(path,'HEAD')
        except (OSError, ValueError, subprocess.SubprocessError):
            return messagebox.showerror('Cannot read HEAD','Check repository access and make sure it contains commits.')
        name = simpledialog.askstring('Project name','Use the same name to update this index.',
                                     initialvalue=re.sub('[^A-Za-z0-9_.-]','-',path.name)[:80])
        if not name:
            return
        if not re.fullmatch('[A-Za-z0-9_.-]{1,80}',name) or name in ('.','..','haxy'):
            return messagebox.showerror('Invalid name','Use letters, digits, dots, underscores or hyphens. The demo reserves haxy.')
        if not messagebox.askyesno('Index local history?',f'{path}\n{tip}\n\nStore code and author metadata locally for up to 200 commits?'):
            return
        self.add.configure(state='disabled')
        self.status.set('Indexing history. You can continue exploring previous imports.')
        task = self.worker.submit(import_local,self.data,name,path,tip)

        def finish():
            if not task.done():
                return self.root.after(150,finish)
            self.add.configure(state='normal')
            try:
                result = task.result()
            except Exception as exc:
                self.status.set(f'Import failed ({type(exc).__name__}). Check access, project name and local storage.')
                return
            self.refresh(name)
            self.status.set(f"{result['commits']} commits • {result['reused']} reused • {len(result['warnings'])} warnings")
        finish()

    def search(self):
        name, query = self.project.get(), self.query.get().strip()
        self.reset()
        if not name or not query:
            return
        try:
            self.rows = self.index.retrieve(name,query,limit=30)
        except (ValueError, sqlite3.Error, OverflowError):
            self.status.set('Search failed. Check the query and date range or reopen the index.')
            return
        for row in self.rows:
            self.listing.insert('end',f"  {row['sha'][:7]}   {row['path']}   L{row['start']}  {row['side']}")
        self.status.set(f"{len(self.rows)} results shown  •  Select a revision to inspect its evidence.")
        if self.rows:
            self.listing.selection_set(0)
            self.detail()

    def detail(self):
        selection = self.listing.curselection()
        if not selection:
            return
        row = self.rows[selection[0]]
        data = self.index.open_evidence(self.project.get(),row['id'])
        self.show(row['commit_message'].split('\n')[0] + '\n' + format_citation(row)['label'],
                  row['text'] + '\n\nOriginal diff\n\n' + data['original_diff'])

    def close(self):
        if self.add.instate(['disabled']):
            return messagebox.showinfo('Import running','Allow the local index to finish before closing.')
        self.worker.shutdown()
        self.store.close()
        self.root.destroy()


def main():
    root = tk.Tk()
    Explorer(root,default_data())
    root.mainloop()


if __name__ == '__main__':
    main()
