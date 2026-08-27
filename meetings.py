import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import get_connection
from utils import validate_date, validate_time
from tkcalendar import Calendar, DateEntry

class MeetingManagement:
    def __init__(self, master, user):
        self.master = master
        self.user = user
        self.master.title("OMMS - Manage Meetings")
        self.master.geometry("1000x700")
        self.current_meeting_id = None
        self.create_widgets()
        self.load_meetings()
        
    def create_widgets(self):
            # Left frame – form
            form_frame = ttk.LabelFrame(self.master, text="Meeting Details", padding="10")
            form_frame.grid(row=0, column=0, padx=10, pady=10, sticky="n")

            # Title
            ttk.Label(form_frame, text="Title:").grid(row=0, column=0, sticky="w", pady=3)
            self.title_entry = ttk.Entry(form_frame, width=30)
            self.title_entry.grid(row=0, column=1, pady=3, padx=5)

            # Date Picker (Calendar)
            ttk.Label(form_frame, text="Date:").grid(row=1, column=0, sticky="w", pady=3)
            self.date_entry = DateEntry(form_frame, width=28, background='darkblue',
                                        foreground='white', borderwidth=2,
                                        date_pattern='yyyy-mm-dd')   # format matches validation
            self.date_entry.grid(row=1, column=1, pady=3, padx=5)

            # Time Picker (Combobox)
            ttk.Label(form_frame, text="Time (HH:MM):").grid(row=2, column=0, sticky="w", pady=3)
            # Generate time options every 30 minutes
            time_options = [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)]
            self.time_var = tk.StringVar()
            self.time_combo = ttk.Combobox(form_frame, textvariable=self.time_var,
                                        values=time_options, width=27)
            self.time_combo.grid(row=2, column=1, pady=3, padx=5)
            self.time_combo.set("09:00")   # default

            # Duration
            ttk.Label(form_frame, text="Duration (min):").grid(row=3, column=0, sticky="w", pady=3)
            self.duration_spin = ttk.Spinbox(form_frame, from_=15, to=180, width=27)
            self.duration_spin.grid(row=3, column=1, pady=3, padx=5)

            # Agenda
            ttk.Label(form_frame, text="Agenda:").grid(row=4, column=0, sticky="w", pady=3)
            self.agenda_text = tk.Text(form_frame, height=5, width=30)
            self.agenda_text.grid(row=4, column=1, pady=3, padx=5)

            # Buttons
            btn_frame = ttk.Frame(form_frame)
            btn_frame.grid(row=5, column=0, columnspan=2, pady=10)
            ttk.Button(btn_frame, text="Create", command=self.create_meeting).pack(side=tk.LEFT, padx=5)
            ttk.Button(btn_frame, text="Update", command=self.update_meeting).pack(side=tk.LEFT, padx=5)
            ttk.Button(btn_frame, text="Cancel", command=self.cancel_meeting).pack(side=tk.LEFT, padx=5)
            ttk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side=tk.LEFT, padx=5)

            # Right frame – meeting list
            list_frame = ttk.LabelFrame(self.master, text="Your Meetings", padding="10")
            list_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

            self.tree = ttk.Treeview(list_frame, columns=("ID", "Title", "Date", "Time", "Duration", "Status"),
                                    show="headings", height=15)
            for col in ("ID", "Title", "Date", "Time", "Duration", "Status"):
                self.tree.heading(col, text=col)
                self.tree.column(col, width=90 if col=="ID" else 120)
            self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
            scroll.pack(side=tk.RIGHT, fill=tk.Y)
            self.tree.configure(yscrollcommand=scroll.set)

            self.tree.bind("<<TreeviewSelect>>", self.on_select)

            # Configure grid weights
            self.master.columnconfigure(1, weight=1)
            self.master.rowconfigure(0, weight=1)

    def load_meetings(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, title, date, time, duration, status
            FROM meetings
            WHERE host_id=?
            ORDER BY date DESC, time DESC
        ''', (self.user[0],))
        for row in cursor.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0])["values"]
        self.current_meeting_id = values[0]
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, values[1])

        # Set date in DateEntry
        self.date_entry.set_date(datetime.strptime(values[2], "%Y-%m-%d").date())

        # Set time in Combobox
        self.time_var.set(values[3])

        self.duration_spin.delete(0, tk.END)
        self.duration_spin.insert(0, values[4])

        # Load agenda
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT agenda FROM meetings WHERE id=?", (self.current_meeting_id,))
        agenda = cursor.fetchone()
        if agenda:
            self.agenda_text.delete("1.0", tk.END)
            self.agenda_text.insert("1.0", agenda[0] or "")
        conn.close()

    def clear_form(self):
        self.title_entry.delete(0, tk.END)
        self.date_entry.set_date(datetime.now().date())   # reset to today
        self.time_var.set("09:00")
        self.duration_spin.delete(0, tk.END)
        self.duration_spin.insert(0, "30")
        self.agenda_text.delete("1.0", tk.END)
        self.current_meeting_id = None

    def validate_inputs(self):
        title = self.title_entry.get().strip()
        date = self.date_entry.get()   # returns string in yyyy-mm-dd
        time = self.time_var.get().strip()
        duration = self.duration_spin.get().strip()

        if not all([title, date, time, duration]):
            messagebox.showerror("Error", "All fields are required")
            return False, None
        if not validate_date(date):
            messagebox.showerror("Error", "Invalid date (use YYYY-MM-DD)")
            return False, None
        if not validate_time(time):
            messagebox.showerror("Error", "Invalid time (use HH:MM)")
            return False, None
        try:
            dur = int(duration)
            if dur < 15:
                messagebox.showerror("Error", "Duration must be at least 15 minutes")
                return False, None
        except ValueError:
            messagebox.showerror("Error", "Duration must be a number")
            return False, None
        return True, (title, date, time, dur)

    def create_meeting(self):
        valid, data = self.validate_inputs()
        if not valid:
            return
        title, date, time, dur = data
        agenda = self.agenda_text.get("1.0", tk.END).strip()

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO meetings (title, date, time, duration, agenda, host_id, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (title, date, time, dur, agenda, self.user[0], "Scheduled"))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Meeting created!")
        self.clear_form()
        self.load_meetings()

    def update_meeting(self):
        if not self.current_meeting_id:
            messagebox.showerror("Error", "Select a meeting first")
            return
        valid, data = self.validate_inputs()
        if not valid:
            return
        title, date, time, dur = data
        agenda = self.agenda_text.get("1.0", tk.END).strip()

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE meetings
            SET title=?, date=?, time=?, duration=?, agenda=?, updated_at=CURRENT_TIMESTAMP
            WHERE id=? AND host_id=?
        ''', (title, date, time, dur, agenda, self.current_meeting_id, self.user[0]))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Meeting updated!")
        self.clear_form()
        self.load_meetings()

    def cancel_meeting(self):
        if not self.current_meeting_id:
            messagebox.showerror("Error", "Select a meeting")
            return
        if messagebox.askyesno("Confirm", "Cancel this meeting?"):
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE meetings SET status='Cancelled' WHERE id=?", (self.current_meeting_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Info", "Meeting cancelled")
            self.clear_form()
            self.load_meetings()

        if not self.current_meeting_id:
            messagebox.showerror("Error", "Select a meeting")
            return
        if messagebox.askyesno("Confirm", "Cancel this meeting?"):
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE meetings SET status='Cancelled' WHERE id=?", (self.current_meeting_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Info", "Meeting cancelled")
            self.clear_form()
            self.load_meetings()