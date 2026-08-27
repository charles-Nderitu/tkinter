# login and registration routes
import tkinter as tk
from tkinter import messagebox,ttk
import hashlib
from database import get_connection, setup_database

class LoginWindow:
        def __init__(self, master):
                self.master = master
                self.master.title("Login")
                self.master.geometry("400x400")
                self.master.resizable(False, False)
                self.create_widgets()

        def create_widgets(self):
                tk.Label(self.master, text="Online Meeting Management System",
                        font=("Helvetica", 12, "bold")).pack(pady=20)
                tk.Label(self.master, text="Username:").pack(pady=5)
                self.username_entry = tk.Entry(self.master)
                self.username_entry.pack(pady=5)
                
                tk.Label(self.master, text="Password:").pack(pady=5)
                self.password_entry = tk.Entry(self.master, show="*",width=20)
                self.password_entry.pack(pady=5)
                
                tk.Button(self.master, text="Login", command=self.login,
                        width=20,bg="lightblue",fg="red").pack(pady=10)
                tk.Button(self.master, text="Register", command=self.open_register,
                        width=20,bg="lightgreen",fg="black").pack(pady=5)
        
        def login(self):
                username = self.username_entry.get()
                password = self.password_entry.get()
                if not username or not password:
                        messagebox.showerror("Error", "Please enter both username and password.")
                        return
                conn = get_connection()
                cursor = conn.cursor()
                hashed_password = hashlib.sha256(password.encode()).hexdigest()
                cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?",
                        (username, hashed_password))
                user = cursor.fetchone()
                conn.close()
                
                if user:
                        messagebox.showinfo("Success", "Login successful!")
                        self.master.destroy()
                        # Open the main application window here
                        from main import MainApp
                        root=tk.Tk()
                        app=MainApp(root,user)
                        root.mainloop()
                else:
                        messagebox.showerror("Error", "Invalid username or password.")
        def open_register(self):
                RegisterWindow(tk.Toplevel(self.master))
class RegisterWindow:
        def __init__(self, master):
                self.master = master
                self.master.title("Register")
                self.master.geometry("400x400")
                self.master.resizable(False, False)
                self.create_widgets()

        def create_widgets(self):
                tk.Label(self.master, text="Register New User",
                        font=("Helvetica", 12, "bold")).pack(pady=20)
                tk.Label(self.master, text="Username:").pack(pady=5)
                self.username_entry = tk.Entry(self.master)
                self.username_entry.pack(pady=5)
                
                tk.Label(self.master, text="Password:").pack(pady=5)
                self.password_entry = tk.Entry(self.master, show="*",width=20)
                self.password_entry.pack(pady=5)

                tk.Label(self.master, text="Confirm Password:").pack(pady=5)
                self.confirm_password_entry = tk.Entry(self.master, show="*",width=20)
                self.confirm_password_entry.pack(pady=5)
                
                tk.Label(self.master, text="Email:").pack(pady=3)
                self.email_entry = tk.Entry(self.master, width=30)
                self.email_entry.pack(pady=3)

                tk.Label(self.master, text="Role (host/participant):").pack(pady=3)
                self.role_var = tk.StringVar(value="participant")
                ttk.Combobox(self.master, textvariable=self.role_var,
                        values=["host", "participant", "admin"], width=27).pack(pady=3)

                tk.Button(self.master, text="Register", command=self.register,
                                width=20,bg="lightblue",fg="red").pack(pady=10)

        def register(self):
                username = self.username_entry.get()
                password = self.password_entry.get()
                confirm_password = self.confirm_password_entry.get()
                email=self.email_entry.get()
                role=self.role_var.get()
                
                if not all([username, password, confirm_password,email,role]):
                        messagebox.showerror("Error", "Please fill in all fields.")
                        return
                if password != confirm_password:
                        messagebox.showerror("Error", "Passwords do not match.")
                        return
                
                conn = get_connection()
                cursor = conn.cursor()
                try:
                        hashed=hashlib.sha256(password.encode()).hexdigest()
                        cursor.execute("INSERT INTO users (username, password,email,role) VALUES (?, ?, ?,?)",
                                (username, hashed,email,role))
                        conn.commit()
                        messagebox.showinfo("Success", "Registration successful!")
                        self.master.destroy()
                except Exception as e:
                        messagebox.showerror("Error", f"Registration failed: {e}")
                finally:
                        conn.close()
                        