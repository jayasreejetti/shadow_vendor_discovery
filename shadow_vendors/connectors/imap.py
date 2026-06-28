from imapclient import IMAPClient
import email
from email.header import decode_header
from datetime import datetime,UTC
from typing import List

from shadow_vendors.models.schemas import EmailRecord


class IMAPConnector:

    def __init__(self, host: str, email_id: str, password: str):
        self.host = host
        self.email_id = email_id
        self.password = password

    def _decode(self, value):
        if not value:
            return ""

        decoded = decode_header(value)[0]

        if isinstance(decoded[0], bytes):
            return decoded[0].decode(decoded[1] or "utf-8", errors="ignore")

        return decoded[0]

    def fetch_emails(self, limit: int = 100) -> List[EmailRecord]:

        records = []
        print("=" * 60)
        print("HOST     :", repr(self.host))
        print("EMAIL_ID :", repr(self.email_id))
        print("PASSWORD :", "***" if self.password else None)
        print("=" * 60)

        with IMAPClient(self.host, ssl=True) as server:

            server.login(self.email_id, self.password)

            server.select_folder("INBOX")

            messages = server.search(["ALL"])

            messages = messages[-limit:]

            response = server.fetch(messages, ["RFC822"])

            for uid, data in response.items():

                msg = email.message_from_bytes(data[b"RFC822"])

                sender = msg.get("From", "")
                recipient = msg.get("To", "")
                subject = self._decode(msg.get("Subject"))

                date_header = msg.get("Date")

                try:
                    date = email.utils.parsedate_to_datetime(date_header)
                except Exception:
                    date = datetime.now(UTC)

                body = ""

                if msg.is_multipart():

                    for part in msg.walk():

                        if part.get_content_type() == "text/plain":

                            try:
                                body = part.get_payload(decode=True).decode(
                                    errors="ignore"
                                )
                            except Exception:
                                pass

                            break

                else:

                    try:
                        body = msg.get_payload(decode=True).decode(errors="ignore")
                    except Exception:
                        body = ""

                sender_email = email.utils.parseaddr(sender)[1]

                domain = sender_email.split("@")[-1].lower()

                records.append(
                    EmailRecord(
                        message_id=str(uid),
                        sender=sender_email,
                        sender_domain=domain,
                        recipient=recipient,
                        subject=subject,
                        body=body,
                        date=date,
                    )
                )

        return records