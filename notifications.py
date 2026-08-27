import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from database import get_connection

class NotificationSystem:
    def __init__(self, master, user):
        self.master = master
        self.user = user
        self.master.after(10000, self.check_reminders)  # check every 10 seconds

    def check_reminders(self):
        now = datetime.now()
        reminder_time = now + timedelta(minutes=10)
        conn = get_connection()
        cursor = conn.cursor()
        # Find meetings starting within the next 10 minutes
        cursor.execute('''
            SELECT id, title, date, time, agenda
            FROM meetings
            WHERE date=? AND time BETWEEN ? AND ?
            AND status='Scheduled'
        ''', (now.strftime('%Y-%m-%d'),
              now.strftime('%H:%M'),
              reminder_time.strftime('%H:%M')))
        meetings = cursor.fetchall()
        conn.close()

        for m in meetings:
            self.show_reminder(m[1], m[2], m[3], m[4])

        # Schedule next check
        self.master.after(10000, self.check_reminders)

    def show_reminder(self, title, date, time, agenda):
        win = tk.Toplevel(self.master)
        win.title("Meeting Reminder")
        win.geometry("400x250")
        win.transient(self.master)
        win.grab_set()

        tk.Label(win, text="⏰ UPCOMING MEETING", font=("Arial", 16, "bold")).pack(pady=10)
        tk.Label(win, text=f"Title: {title}").pack()
        tk.Label(win, text=f"Date: {date} at {time}").pack()
        tk.Label(win, text=f"Agenda: {agenda or 'No agenda'}").pack(pady=5)
        tk.Button(win, text="Dismiss", command=win.destroy).pack(pady=10)
        win.after(30000, win.destroy)  # auto close after 30 sec

    @staticmethod
    def notify_schedule_change(master, meeting_title, change_type):
        win = tk.Toplevel(master)
        win.title("Schedule Update")
        win.geometry("350x150")
        tk.Label(win, text="📅 Schedule Updated", font=("Arial", 12, "bold")).pack(pady=5)
        tk.Label(win, text=f"Meeting '{meeting_title}' has been {change_type}.").pack(pady=10)
        tk.Button(win, text="OK", command=win.destroy).pack(pady=10)