import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection
from meetings import MeetingManagement  # to view details (optional)

class SearchHistory:
    def __init__(self, master, user):
        self.master = master
        self.user = user
        self.master.title("OMMS - Search & History")
        self.master.geometry("900x600")
        self.create_widgets()
        self.load_all()

    def create_widgets(self):
        main = ttk.Frame(self.master, padding="10")
        main.pack(fill=tk.BOTH, expand=True)

        # Search frame
        search_frame = ttk.LabelFrame(main, text="Search", padding="10")
        search_frame.pack(fill=tk.X, pady=5)

        ttk.Label(search_frame, text="Keyword:").grid(row=0, column=0, padx=5)
        self.keyword_entry = ttk.Entry(search_frame, width=20)
        self.keyword_entry.grid(row=0, column=1, padx=5)

        ttk.Label(search_frame, text="Date (YYYY-MM-DD):").grid(row=0, column=2, padx=5)
        self.date_entry = ttk.Entry(search_frame, width=15)
        self.date_entry.grid(row=0, column=3, padx=5)

        ttk.Label(search_frame, text="Host:").grid(row=0, column=4, padx=5)
        self.host_entry = ttk.Entry(search_frame, width=15)
        self.host_entry.grid(row=0, column=5, padx=5)

        ttk.Button(search_frame, text="Search", command=self.search).grid(row=0, column=6, padx=5)
        ttk.Button(search_frame, text="Clear", command=self.clear_search).grid(row=0, column=7, padx=5)

        # Results tree
        list_frame = ttk.LabelFrame(main, text="Meetings", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.tree = ttk.Treeview(list_frame, columns=("ID", "Title", "Date", "Time", "Duration", "Host", "Status"),
                                 show="headings", height=12)
        for col in ("ID", "Title", "Date", "Time", "Duration", "Host", "Status"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=70 if col=="ID" else 120)
        self.tree.pack(fill=tk.BOTH, expand=True)

        scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scroll.set)

        self.tree.bind("<Double-1>", self.view_details)

        # Status bar
        self.status = ttk.Label(main, text="Ready", relief=tk.SUNKEN)
        self.status.pack(fill=tk.X, pady=5)

    def load_all(self):
        self.clear_search()
        self.search()

    def search(self):
        keyword = self.keyword_entry.get().strip()
        date = self.date_entry.get().strip()
        host = self.host_entry.get().strip()

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = get_connection()
        cursor = conn.cursor()
        query = '''
            SELECT m.id, m.title, m.date, m.time, m.duration, u.username, m.status
            FROM meetings m
            JOIN users u ON m.host_id = u.id
            WHERE 1=1
        '''
        params = []
        if keyword:
            query += " AND (m.title LIKE ? OR m.agenda LIKE ?)"
            params.extend([f'%{keyword}%', f'%{keyword}%'])
        if date:
            query += " AND m.date = ?"
            params.append(date)
        if host:
            query += " AND u.username LIKE ?"
            params.append(f'%{host}%')
        query += " ORDER BY m.date DESC, m.time DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()
        for row in rows:
            self.tree.insert("", "end", values=row)
        self.status.config(text=f"Found {len(rows)} meeting(s)")
        conn.close()

    def clear_search(self):
        self.keyword_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.host_entry.delete(0, tk.END)
        self.search()

    def view_details(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        meeting_id = self.tree.item(selected[0])["values"][0]
        # Open MeetingManagement in read-only or edit mode? For simplicity, we open a detail window.
        # Alternatively, you can open the MeetingManagement form with the meeting loaded.
        # Here we just show a messagebox with info.
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT title, date, time, duration, agenda FROM meetings WHERE id=?", (meeting_id,))
        data = cursor.fetchone()
        conn.close()
        if data:
            msg = f"Title: {data[0]}\nDate: {data[1]}\nTime: {data[2]}\nDuration: {data[3]} min\nAgenda: {data[4] or 'None'}"
            messagebox.showinfo("Meeting Details", msg)