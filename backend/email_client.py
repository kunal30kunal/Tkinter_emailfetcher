import imaplib
import email
from email.header import decode_header
from tkinter import messagebox
from bs4 import BeautifulSoup


class EmailClient:


    def __init__(self, imap_server, email_id, password):
        self.imap_server = imap_server
        self.email_id = email_id
        self.password = password
        self._connection = None
        self.use_dummy = False

    def login(self):

        if not self.email_id or not self.password:
            messagebox.showerror("Invalid Input", "Please provide both Email ID and App Password.")
            if messagebox.askyesno("Continue with Sample Data?", "No credentials provided. Use sample data instead?"):
                self.use_dummy = True
            return False

        try:
            conn = imaplib.IMAP4_SSL(self.imap_server, 993)
            conn.login(self.email_id, self.password)
            self._connection = conn
            return True
        except imaplib.IMAP4.error as exc:
            messagebox.showerror(
                "Authentication Error",
                f"Login failed — please verify your credentials.\n\nDetails: {exc}"
            )
            if messagebox.askyesno("Use Sample Data?", "Would you like to use sample (dummy) data instead?"):
                self.use_dummy = True
            return False
        except OSError as network_err:
            messagebox.showerror("Network Error", f"Unable to reach server:\n{network_err}")
            if messagebox.askyesno("Use Sample Data?", "Would you like to continue with sample data?"):
                self.use_dummy = True
            return False
        except Exception as exc:
            messagebox.showerror("Login Error", f"Unexpected issue: {exc}")
            return False

    def fetch_emails(self, start_date, end_date, limit=50):

        if self.use_dummy:
            from backend.dummy_data import get_dummy_emails
            items = get_dummy_emails(str(start_date), str(end_date))
            for it in items:
                it.update({
                    "start_date": str(start_date),
                    "end_date": str(end_date),
                    "emails_count": len(items)
                })
            return items

        if not self._connection:
            return []

        self._connection.select("inbox")
        since_token = start_date.strftime("%d-%b-%Y")
        before_token = end_date.strftime("%d-%b-%Y")

        status, data = self._connection.search(None, f'(SINCE "{since_token}" BEFORE "{before_token}")')
        if status != "OK" or not data:
            messagebox.showinfo("No Emails", "No messages found for the selected date range.")
            return []

        ids = data[0].split()[-limit:]
        out = []

        for mid in ids:
            stat, msg_parts = self._connection.fetch(mid, "(RFC822)")
            if stat != "OK" or not msg_parts:
                continue
            raw = email.message_from_bytes(msg_parts[0][1])
            subj = self._decode_subject(raw)
            sender_name, sender_addr = self._parse_from(raw)
            body = self._get_body_text(raw)

            out.append({
                "name": sender_name,
                "email": sender_addr,
                "subject": subj,
                "body": body,
                "date": raw.get("Date", "Unknown"),
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d"),
            })

        for item in out:
            item["emails_count"] = len(out)

        if not out:
            messagebox.showinfo("No Emails", "There are no emails in the selected date range.")

        return out

    def _decode_subject(self, msg):
        raw = msg.get("Subject")
        if not raw:
            return "(No Subject)"
        parts = decode_header(raw)
        decoded = []
        for fragment, enc in parts:
            if isinstance(fragment, bytes):
                try:
                    decoded.append(fragment.decode(enc or "utf-8", errors="replace"))
                except Exception:
                    decoded.append(fragment.decode("utf-8", errors="replace"))
            else:
                decoded.append(fragment)
        return " ".join(decoded).strip()

    def _parse_from(self, msg):
        frm = msg.get("From", "Unknown Sender")
        if "<" in frm and ">" in frm:
            name_part, addr_part = frm.split("<", 1)
            name = name_part.replace('"', "").strip()
            addr = addr_part.replace(">", "").strip()
        else:
            name = frm.strip()
            addr = frm.strip()
        return name, addr

    def _get_body_text(self, msg):
        def _decode_part(part):
            payload = part.get_payload(decode=True)
            if not payload:
                return ""
            text = payload.decode("utf-8", errors="replace")
            if part.get_content_type() == "text/html":
                return BeautifulSoup(text, "html.parser").get_text("\n", strip=True)
            return text

        if msg.is_multipart():
            for p in msg.walk():
                if p.get_content_disposition() == "attachment":
                    continue
                if p.get_content_type() in ("text/plain", "text/html"):
                    txt = _decode_part(p)
                    if txt:
                        return txt.strip()
        else:
            return _decode_part(msg).strip()
        return "(No Content)"

    def logout(self):
        if self._connection:
            try:
                try:
                    self._connection.close()
                except Exception:
                    pass
                self._connection.logout()
            except Exception:
                pass
