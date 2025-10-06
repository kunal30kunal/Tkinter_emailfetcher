import tkinter as tk
from tkinter import messagebox, ttk
from tkcalendar import DateEntry
from PIL import Image, ImageTk
import threading
from backend.email_client import EmailClient
from backend.dummy_data import get_dummy_emails
from gui.dashboard import Dashboard


class FilterScreen:

    def __init__(self, root):
        self.root = root
        self.root.title("Email Retriever")
        self.root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}")
        self.root.configure(bg="#eef4fb")

        self._setup_bg()
        self._header()
        self._build_form()
        self._build_progress()

    def _setup_bg(self):
        try:
            p = r"C:\Users\kunal\PycharmProjects\PythonProject4\assests\image.png"
            img = Image.open(p)
            img = img.resize((self.root.winfo_screenwidth(), self.root.winfo_screenheight()), Image.Resampling.LANCZOS)
            self._bg_photo = ImageTk.PhotoImage(img)
            tk.Label(self.root, image=self._bg_photo).place(x=0, y=0, relwidth=1, relheight=1)
        except Exception:
            self.root.configure(bg="#eef4fb")

    def _header(self):
        header = tk.Frame(self.root, height=60, bg="#2a6fdb")
        header.pack(fill="x")
        tk.Label(header, text="✉️ Mail Fetcher", font=("Segoe UI", 18, "bold"),
                 bg="#2a6fdb", fg="white").pack(side="left", padx=20, pady=10)

    def _build_form(self):
        self.container = tk.Frame(self.root, bg="#ffffff", padx=25, pady=25, highlightthickness=1)
        self.container.place(relx=0.5, rely=0.5, anchor="center")

        lbl_email = tk.Label(self.container, text="Email:", bg="#ffffff", font=("Arial", 12))
        lbl_email.grid(row=0, column=0, sticky="w", pady=6)
        self.email_entry = tk.Entry(self.container, width=32, font=("Arial", 12))
        self.email_entry.grid(row=0, column=1, pady=6, padx=6)

        lbl_pass = tk.Label(self.container, text="App Password:", bg="#ffffff", font=("Arial", 12))
        lbl_pass.grid(row=1, column=0, sticky="w", pady=6)
        self.password_entry = tk.Entry(self.container, width=32, font=("Arial", 12), show="*")
        self.password_entry.grid(row=1, column=1, pady=6, padx=6)

        tk.Label(self.container, text="From:", bg="#ffffff", font=("Arial", 12)).grid(row=2, column=0, sticky="w")
        self.start_date = DateEntry(self.container, width=18, date_pattern="yyyy-mm-dd", font=("Arial", 12))
        self.start_date.grid(row=2, column=1, pady=6, padx=6)

        tk.Label(self.container, text="To:", bg="#ffffff", font=("Arial", 12)).grid(row=3, column=0, sticky="w")
        self.end_date = DateEntry(self.container, width=18, date_pattern="yyyy-mm-dd", font=("Arial", 12))
        self.end_date.grid(row=3, column=1, pady=6, padx=6)

        self.fetch_btn = tk.Button(self.container, text="Fetch", width=22, bg="#28a745", fg="white",
                                   font=("Arial", 12, "bold"), command=self._start_fetch_thread)
        self.fetch_btn.grid(row=4, column=0, columnspan=2, pady=16)

    def _build_progress(self):
        self.progress = ttk.Progressbar(self.container, mode="indeterminate", length=260)
        self.progress.grid(row=5, column=0, columnspan=2, pady=6)
        self.progress.grid_remove()

        self.loading_lbl = tk.Label(self.container, text="Loading — please wait...", font=("Arial", 10, "italic"),
                                    bg="#ffffff", fg="#333333")
        self.loading_lbl.grid(row=6, column=0, columnspan=2, pady=4)
        self.loading_lbl.grid_remove()

    def _start_fetch_thread(self):
        self._show_loading()
        threading.Thread(target=self._fetch_emails, daemon=True).start()

    def _fetch_emails(self):
        eid = self.email_entry.get().strip()
        pwd = self.password_entry.get().strip()
        start = self.start_date.get_date()
        end = self.end_date.get_date()

        client = EmailClient("imap.gmail.com", eid, pwd)
        if client.login():
            self._open_dashboard(client=client, start=start, end=end, dynamic=True)
        elif client.use_dummy:
            emails = get_dummy_emails(str(start), str(end))
            self._open_dashboard(emails=emails, start=start, end=end, dynamic=False)
        else:
            self._hide_loading()
            messagebox.showerror("Login Error", "Unable to fetch emails and not in dummy mode.")

    def _open_dashboard(self, client=None, emails=None, start=None, end=None, dynamic=False):
        self.root.after(0, lambda: self._launch_dashboard(client, emails, start, end, dynamic))

    def _launch_dashboard(self, client, emails, start, end, dynamic):
        self._hide_loading()
        Dashboard(self.root, email_client=client, emails=emails, start=start, end=end,
                  dynamic=dynamic, back_callback=self._reset_form)

    def _show_loading(self):
        self.progress.grid()
        self.progress.start(8)
        self.loading_lbl.grid()
        self.fetch_btn.config(state="disabled")

    def _hide_loading(self):
        self.progress.stop()
        self.progress.grid_remove()
        self.loading_lbl.grid_remove()
        self.fetch_btn.config(state="normal")

    def _reset_form(self):
        self.email_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        try:
            self.start_date.set_date("")
            self.end_date.set_date("")
        except Exception:
            pass
        self.root.deiconify()
