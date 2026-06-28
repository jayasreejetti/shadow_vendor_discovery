from enum import Enum

from shadow_vendors.connectors.imap import IMAPConnector


class EmailSource(str, Enum):
    SAMPLE = "sample"
    IMAP = "imap"
    CHROME = "chrome"
    GMAIL = "gmail"
    OUTLOOK = "outlook"


class EmailLoader:

    @staticmethod
    def load(source: EmailSource, **kwargs):

        if source == EmailSource.IMAP:
            connector = IMAPConnector(
                host=kwargs["host"],
                email_id=kwargs["email_id"],
                password=kwargs["password"],
            )
            return connector.fetch_emails()

        elif source == EmailSource.SAMPLE:
            raise NotImplementedError("Sample loader not added yet.")

        elif source == EmailSource.CHROME:
            raise NotImplementedError("Chrome extension loader not added yet.")

        elif source == EmailSource.GMAIL:
            raise NotImplementedError("Gmail API loader not added yet.")

        elif source == EmailSource.OUTLOOK:
            raise NotImplementedError("Outlook loader not added yet.")

        raise ValueError("Unknown email source")