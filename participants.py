import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection

class ParticipantManagement:
    def __init__(self, master, user, meeting_id):
        self.master = master
        self.user = user
        self.meeting_id = meeting_id
        self.master.title("OMMS - Manage Participants")
        self.master.geometry("600x500")
        self.create_widgets()
        self.load_participants()

    def create_widgets(self):
        main = ttk.Frame(self.master, padding="10")
        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main, text="Participant Management", font=("Arial", 14, "bold")).pack(pady=5)

        # Add participant
        add_frame = ttk.LabelFrame(main, text="Add Participant", padding="10")
        add_frame.pack(fill=tk.X, pady=5)
        ttk.Label(add_frame, text="Name:").pack(side=tk.LEFT, padx=5)
        self.name_entry = ttk.Entry(add_frame, width=30)
        self.name_entry.pack(side=tk.LEFT, padx=5)
        ttk.Button(add_frame, text="Add", command=self.add_participant).pack(side=tk.LEFT, padx=5)

        # List of participants
        list_frame = ttk.LabelFrame(main, text="Participants", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.tree = ttk.Treeview(list_frame, columns=("Name", "Status", "Confirmed At"),
                                 show="headings", height=10)
        self.tree.heading("Name", text="Name")
        self.tree.heading("Status", text="Status")
        self.tree.heading("Confirmed At", text="Confirmed At")
        self.tree.column("Name", width=200)
        self.tree.column("Status", width=100)
        self.tree.column("Confirmed At", width=150)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # Buttons
        btn_frame = ttk.Frame(main)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Remove Selected", command=self.remove_participant).pack(side=tk.LEFT, padx=5)
        if self.is_participant():
            ttk.Button(btn_frame, text="Confirm Attendance", command=lambda: self.update_status("Confirmed")).pack(side=tk.LEFT, padx=5)
            ttk.Button(btn_frame, text="Decline Attendance", command=lambda: self.update_status("Declined")).pack(side=tk.LEFT, padx=5)

    def is_participant(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM meeting_participants WHERE meeting_id=? AND participant_name=?",
                       (self.meeting_id, self.user[1]))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists

    def load_participants(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT participant_name, status, confirmed_at FROM meeting_participants WHERE meeting_id=?",
                       (self.meeting_id,))
        for row in cursor.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def add_participant(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter a name")
            return
        conn = get_connection()
        cursor = conn.cursor()
        # Check if already exists
        cursor.execute("SELECT id FROM meeting_participants WHERE meeting_id=? AND participant_name=?",
                       (self.meeting_id, name))
        if cursor.fetchone():
            messagebox.showerror("Error", "Participant already exists")
            conn.close()
            return
        cursor.execute("INSERT INTO meeting_participants (meeting_id, participant_name, status) VALUES (?, ?, ?)",
                       (self.meeting_id, name, "Pending"))
        conn.commit()
        conn.close()
        self.name_entry.delete(0, tk.END)
        self.load_participants()
        messagebox.showinfo("Success", f"{name} added")

    def remove_participant(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a participant")
            return
        name = self.tree.item(selected[0])["values"][0]
        if messagebox.askyesno("Confirm", f"Remove {name}?"):
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM meeting_participants WHERE meeting_id=? AND participant_name=?",
                           (self.meeting_id, name))
            conn.commit()
            conn.close()
            self.load_participants()

    def update_status(self, status):
        if not self.is_participant():
            messagebox.showerror("Error", "You are not a participant of this meeting")
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE meeting_participants
            SET status=?, confirmed_at=CURRENT_TIMESTAMP
            WHERE meeting_id=? AND participant_name=?
        ''', (status, self.meeting_id, self.user[1]))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", f"Status updated to {status}")
        self.load_participants()