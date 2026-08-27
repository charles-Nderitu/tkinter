import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import shutil
import sqlite3
import pandas as pd
from datetime import datetime
from database import DB_NAME

class BackupRestore:
    def __init__(self, master):
        self.master = master
        self.master.title("OMMS - Backup & Restore")
        self.master.geometry("500x300")
        self.create_widgets()

    def create_widgets(self):
        main = ttk.Frame(self.master, padding="20")
        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main, text="Data Backup & Restore", font=("Arial", 14, "bold")).pack(pady=10)

        # Backup
        ttk.Label(main, text="Create a backup of all meeting data.").pack(pady=5)
        ttk.Button(main, text="📦 Create Backup", command=self.create_backup, width=25).pack(pady=10)

        # Restore
        ttk.Label(main, text="Restore data from a backup file.").pack(pady=5)
        ttk.Button(main, text="📂 Restore from Backup", command=self.restore_backup, width=25).pack(pady=10)

        self.status = ttk.Label(main, text="Ready", relief=tk.SUNKEN)
        self.status.pack(fill=tk.X, pady=10)

    def create_backup(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"omms_backup_{timestamp}.db"
        try:
            shutil.copy2(DB_NAME, backup_file)
            self.export_csv(timestamp)
            self.status.config(text=f"Backup created: {backup_file}")
            messagebox.showinfo("Success", f"Backup saved as {backup_file}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status.config(text="Backup failed")

    def export_csv(self, timestamp):
        """Export tables to CSV for readability."""
        conn = sqlite3.connect(DB_NAME)
        tables = ["meetings", "meeting_participants", "meeting_notes"]
        for table in tables:
            df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
            df.to_csv(f"{table}_{timestamp}.csv", index=False)
        conn.close()

    def restore_backup(self):
        filename = filedialog.askopenfilename(
            title="Select Backup File",
            filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")]
        )
        if not filename:
            return
        if not messagebox.askyesno("Confirm", "This will overwrite current data. Continue?"):
            return
        try:
            # Backup current before restore
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            shutil.copy2(DB_NAME, f"omms_pre_restore_{timestamp}.db")
            # Restore
            shutil.copy2(filename, DB_NAME)
            self.status.config(text=f"Restored from {filename}")
            messagebox.showinfo("Success", "Data restored successfully")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status.config(text="Restore failed")