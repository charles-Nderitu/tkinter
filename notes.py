import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection

class MeetingNotes:
    def __init__(self, master, user, meeting_id):
        self.master = master
        self.user = user
        self.meeting_id = meeting_id
        self.master.title("OMMS - Meeting Notes")
        self.master.geometry("700x600")
        self.create_widgets()
        self.load_notes()

    def create_widgets(self):
        main = ttk.Frame(self.master, padding="10")
        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main, text="Meeting Notes", font=("Arial", 14, "bold")).pack(pady=5)

        # Meeting info
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT title, date, time FROM meetings WHERE id=?", (self.meeting_id,))
        info = cursor.fetchone()
        conn.close()
        if info:
            ttk.Label(main, text=f"{info[0]} - {info[1]} {info[2]}", font=("Arial", 10, "italic")).pack(pady=5)

        # Add note
        note_frame = ttk.LabelFrame(main, text="Add Note", padding="10")
        note_frame.pack(fill=tk.X, pady=5)
        self.note_text = tk.Text(note_frame, height=6, width=60)
        self.note_text.pack(fill=tk.X, pady=5)
        btn_frame = ttk.Frame(note_frame)
        btn_frame.pack()
        ttk.Button(btn_frame, text="Save Note", command=self.save_note).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", command=lambda: self.note_text.delete("1.0", tk.END)).pack(side=tk.LEFT, padx=5)

        # Note history
        history_frame = ttk.LabelFrame(main, text="Note History", padding="10")
        history_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.tree = ttk.Treeview(history_frame, columns=("Date", "Note", "Author"), show="headings", height=8)
        self.tree.heading("Date", text="Date")
        self.tree.heading("Note", text="Note")
        self.tree.heading("Author", text="Author")
        self.tree.column("Date", width=150)
        self.tree.column("Note", width=350)
        self.tree.column("Author", width=100)
        self.tree.pack(fill=tk.BOTH, expand=True)

        ttk.Button(main, text="Export Notes", command=self.export_notes).pack(pady=5)

    def save_note(self):
        note = self.note_text.get("1.0", tk.END).strip()
        if not note:
            messagebox.showerror("Error", "Please enter a note")
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO meeting_notes (meeting_id, note, author) VALUES (?, ?, ?)",
                       (self.meeting_id, note, self.user[1]))
        conn.commit()
        conn.close()
        self.note_text.delete("1.0", tk.END)
        self.load_notes()
        messagebox.showinfo("Success", "Note saved")

    def load_notes(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT created_at, note, author FROM meeting_notes WHERE meeting_id=? ORDER BY created_at DESC",
                       (self.meeting_id,))
        for row in cursor.fetchall():
            self.tree.insert("", 0, values=(row[0], row[1], row[2]))
        conn.close()

    def export_notes(self):
        filename = f"meeting_{self.meeting_id}_notes.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"Meeting ID: {self.meeting_id}\n")
            f.write("=" * 50 + "\n\n")
            for item in self.tree.get_children():
                values = self.tree.item(item)["values"]
                f.write(f"[{values[0]}] - {values[2]}\n")
                f.write(f"{values[1]}\n\n")
        messagebox.showinfo("Success", f"Notes exported to {filename}")