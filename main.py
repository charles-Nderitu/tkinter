import tkinter as tk
from tkinter import ttk, messagebox
from meetings import MeetingManagement
from participants import ParticipantManagement
from notifications import NotificationSystem
from notes import MeetingNotes
from search import SearchHistory
from backup import BackupRestore
from database import get_connection

class MainApp:
    def __init__(self, master, user):
        self.master = master
        self.user = user
        self.master.title("Online Meeting Management System")
        self.master.geometry("800x600")
        self.create_widgets()
        
        #start notification checker
        self.notification_system = NotificationSystem(self.master, self.user)
    
    def create_widgets(self):
        # Header
        tk.Label(self.master, text=f"Welcome, {self.user[1]}!",
                font=("Helvetica", 14, "bold")).pack(pady=10)
        
        #Button grid
        btn_frame = tk.Frame(self.master)
        btn_frame.pack(pady=20)
        
        buttons = [
            ("Manage Meetings", self.open_meeting_management),
            ("Manage Participants", self.open_participant_management),
            ("Meeting Notes", self.open_meeting_notes),
            ("Search History", self.open_search_history),
            ("Backup & Restore", self.open_backup_restore),
            ("Logout", self.logout)
        ]
        row,col=0,0
        for text, command in buttons:
            tk.Button(btn_frame, text=text, width=20, height=2,
                    command=command).grid(row=row, column=col, padx=10, pady=10)
            col+=1
            if col>2:
                col=0
                row+=1
    def open_meeting_management(self):
        MeetingManagement(tk.Toplevel(self.master), self.user)
        
    def open_participant_management(self):
        self.select_meeting_for_participants()
    def select_meeting_for_participants(self):
        window = tk.Toplevel(self.master)
        window.title("Select Meeting")
        window.geometry("400x300")
        tk.Label(window, text="Select a meeting to manage participants:",
                font=("Helvetica", 12)).pack(pady=10)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, date, time FROM meetings WHERE host_id = ?", (self.user[0],))
        meetings = cursor.fetchall()
        conn.close()
        
        if not meetings:
            messagebox.showinfo("Info", "No meetings found. Please create a meeting first.")
            window.destroy()
            return
        
        listbox = tk.Listbox(window, width=50,height=10)
        listbox.pack(pady=10)
        for meeting in meetings:
            listbox.insert(tk.END, f"{meeting[1]}-{meeting[2]}{meeting[3]}")
            
        def on_select():
            selected_index = listbox.curselection()
            if not selected_index:
                messagebox.showerror("Error", "Please select a meeting.")
                return
            selected_meeting = meetings[selected_index[0]]
            window.destroy()
            ParticipantManagement(tk.Toplevel(self.master), self.user, selected_meeting[0])
        tk.Button(window, text="Select", command=on_select).pack(pady=10)
        
    def open_meeting_notes(self):
        self.select_meeting_for_notes()

    def select_meeting_for_notes(self):
        window = tk.Toplevel(self.master)
        window.title("Select Meeting")
        window.geometry("400x300")
        tk.Label(window, text="Select a meeting to manage notes:",
                font=("Helvetica", 12)).pack(pady=10)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT m.id, m.title, m.date, m.time FROM meetings m
            LEFT JOIN meeting_participants p ON m.id = p.meeting_id
            WHERE m.host_id = ? OR p.participant_name = ?""",
            (self.user[0], self.user[1]))
        meetings = cursor.fetchall()
        conn.close()

        if not meetings:
            messagebox.showinfo("Info", "No meetings found. Please create a meeting first.")
            window.destroy()
            return

        listbox = tk.Listbox(window, width=50, height=10)
        listbox.pack(pady=10)
        for meeting in meetings:
            listbox.insert(tk.END, f"{meeting[1]}-{meeting[2]}{meeting[3]}")

        def on_select():
            selected_index = listbox.curselection()
            if not selected_index:
                messagebox.showerror("Error", "Please select a meeting.")
                return
            selected_meeting = meetings[selected_index[0]]
            window.destroy()
            MeetingNotes(tk.Toplevel(self.master), self.user, selected_meeting[0])

        tk.Button(window, text="Select", command=on_select).pack(pady=10)

    def open_search_history(self):
        SearchHistory(tk.Toplevel(self.master), self.user)

    def open_backup_restore(self):
        BackupRestore(tk.Toplevel(self.master))

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.master.destroy()
            root = tk.Tk()
            from auth import LoginWindow
            LoginWindow(root)
            root.mainloop()
if __name__ == "__main__":
    root = tk.Tk()
    from auth import LoginWindow
    LoginWindow(root)
    root.mainloop()