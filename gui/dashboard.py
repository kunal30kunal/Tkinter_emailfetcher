import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import csv
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


class Dashboard:

    def __init__(self, root, email_client=None, emails=None,
                 start=None, end=None,
                 dynamic=False, auto_refresh=False, interval=60000,
                 back_callback=None):
        self.root = root
        self.email_client = email_client
        self.dynamic = dynamic
        self.auto_refresh = auto_refresh
        self.interval = interval
        self.start = start
        self.end = end
        self.back_callback = back_callback
        self._dark = False

        self.static_emails = emails or []
        self._displayed = []

        self._setup_window()
        self._build_header()
        self._build_toolbar()
        self._build_table()

        self.refresh_emails()
        if self.dynamic and self.auto_refresh:
            self.win.after(self.interval, self.refresh_emails)

    def _setup_window(self):
        self.root.withdraw()
        self.win = tk.Toplevel(self.root)
        self.win.title("Email Dashboard")
        self.win.geometry(f"{self.root.winfo_screenwidth()}x{self.root.winfo_screenheight()}")
        self.win.configure(bg="#f7f8fa")

    def _build_header(self):
        header = tk.Frame(self.win, bg="#4169E1", height=60)
        header.pack(fill="x")
        if self.back_callback:
            tk.Button(header, text="Back", bg="#d9534f", fg="white", command=self._on_back).pack(side="left", padx=12, pady=10)
        tk.Label(header, text="📧 Email Dashboard", font=("Segoe UI", 18, "bold"), bg="#4169E1", fg="white").pack(side="left", padx=10)

    def _build_toolbar(self):
        toolbar = tk.Frame(self.win, bg="#ecf0f1", height=50)
        toolbar.pack(fill="x", pady=2)

        tk.Label(toolbar, text="Search:", bg="#ecf0f1", font=("Arial", 11, "bold")).pack(side="left", padx=6)
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(toolbar, textvariable=self.search_var, width=40, font=("Arial", 11))
        search_entry.pack(side="left", padx=6, ipady=3)
        search_entry.bind("<KeyRelease>", lambda e: self._apply_search())

        self._add_toolbar_button(toolbar, "Export CSV", self.export_csv)
        self._add_toolbar_button(toolbar, "Export PDF", self.export_pdf)
        self._add_toolbar_button(toolbar, "Toggle Dark", self.toggle_theme)
        self._add_toolbar_button(toolbar, "Refresh", self.refresh_emails)

        self.count_label = tk.Label(toolbar, text="Emails Count: 0", bg="#ecf0f1", font=("Arial", 11, "bold"))
        self.count_label.pack(side="right", padx=16)

    def _add_toolbar_button(self, parent, text, cb):
        tk.Button(parent, text=text, bg="#5a9bd4", fg="white", font=("Arial", 10, "bold"),
                  relief="flat", padx=8, pady=4, command=cb).pack(side="left", padx=6)

    def _build_table(self):
        container = tk.Frame(self.win, bg="white")
        container.pack(fill="both", expand=True, padx=18, pady=18)

        cols = ("#", "Name", "Email", "Start Date", "End Date", "Subject", "Body")
        self.tree = ttk.Treeview(container, columns=cols, show="headings", height=24)
        style = ttk.Style()
        style.configure("Treeview.Heading", font=("Arial", 11, "bold"))
        style.configure("Treeview", font=("Arial", 10), rowheight=26)

        widths = [60, 180, 220, 110, 110, 250, 350]
        for c, w in zip(cols, widths):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="w")

        self.tree.pack(fill="both", expand=True)

    def refresh_emails(self):
        if self.dynamic and self.email_client:
            emails = self.email_client.fetch_emails(self.start, self.end)
        else:
            emails = self.static_emails or []
        self._displayed = emails
        self._populate_table(emails)

    def _populate_table(self, emails):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for idx, m in enumerate(emails, 1):
            preview = str(m.get("body", ""))[:200].replace("\n", " ").replace("\r", " ")
            self.tree.insert("", "end", values=(idx, m.get("name"), m.get("email"),
                                                self.start.strftime("%Y-%m-%d") if self.start else m.get("start_date"),
                                                self.end.strftime("%Y-%m-%d") if self.end else m.get("end_date"),
                                                m.get("subject"), preview))
        self.count_label.config(text=f"Emails Count: {len(emails)}")

    def _apply_search(self):
        q = self.search_var.get().strip().lower()
        if not q:
            self._populate_table(self._displayed)
            return
        filtered = [m for m in self._displayed if any(q in str(m.get(k, "")).lower() for k in ("name", "email", "subject", "body"))]
        self._populate_table(filtered)

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["#", "Name", "Email", "Start Date", "End Date", "Subject", "Body"])
                for item in self.tree.get_children():
                    writer.writerow(self.tree.item(item)["values"])
            messagebox.showinfo("Saved", f"CSV saved: {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save CSV:\n{e}")

    def export_pdf(self):
        path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        try:
            doc = SimpleDocTemplate(path, pagesize=A4)
            styles = getSampleStyleSheet()
            story = [Paragraph("<b>Email Export</b>", styles["Title"]), Spacer(1, 12)]
            for item in self.tree.get_children():
                vals = self.tree.item(item)["values"]
                story.extend([Paragraph(f"<b>{vals[0]}. {vals[5]}</b>", styles["Heading2"]),
                              Paragraph(f"From: {vals[1]} <{vals[2]}>", styles["Normal"]),
                              Paragraph(f"Date Range: {vals[3]} → {vals[4]}", styles["Normal"]),
                              Spacer(1, 6),
                              Paragraph(str(vals[6]), styles["Normal"]),
                              Spacer(1, 12)])
            doc.build(story)
            messagebox.showinfo("Saved", f"PDF saved: {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save PDF:\n{e}")

    def toggle_theme(self):
        style = ttk.Style()
        if not self._dark:
            self._dark = True
            self.win.configure(bg="#111111")
            style.configure("Treeview", background="#1e1e1e", foreground="white", fieldbackground="#1e1e1e")
        else:
            self._dark = False
            self.win.configure(bg="#f7f8fa")
            style.configure("Treeview", background="white", foreground="black", fieldbackground="white")

    def _on_back(self):
        try:
            self.win.destroy()
        except Exception:
            pass
        self.root.deiconify()
        if self.back_callback:
            self.back_callback()
