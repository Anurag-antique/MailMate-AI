
import base64


def decode_email_body(payload):
    """
    Extract the plain-text body from an email payload.
    """

    # Check whether this part contains plain text
    if payload.get("mimeType") == "text/plain":
        data = payload.get("body", {}).get("data")

        if data:
            decoded = base64.urlsafe_b64decode(data + "===")
            return decoded.decode("utf-8", errors="replace")

    # Search nested parts of multipart emails
    for part in payload.get("parts", []):
        result = decode_email_body(part)

        if result:
            return result

    return ""


def fetch_emails(service, max_results=10):
    """
    Fetch the latest emails from the Gmail inbox.
    """

    # Get the list of inbox email IDs
    response = service.users().messages().list(
        userId="me",
        labelIds=["INBOX"],
        maxResults=max_results
    ).execute()

    messages = response.get("messages", [])

    email_list = []

    # Fetch each email individually
    for message in messages:

        email_data = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        payload = email_data.get("payload", {})
        headers = payload.get("headers", [])

        # Convert headers into a dictionary
        header_dict = {
            item["name"].lower(): item["value"]
            for item in headers
        }

        sender = header_dict.get("from", "Unknown")
        subject = header_dict.get("subject", "No Subject")
        date = header_dict.get("date", "Unknown")

        # Extract email body
        body = decode_email_body(payload)

        # Use Gmail snippet if body is unavailable
        if not body:
            body = email_data.get("snippet", "")

        email_list.append({
            "id": message["id"],
            "sender": sender,
            "subject": subject,
            "date": date,
            "body": body,
            "snippet": email_data.get("snippet", "")
        })

    return email_list
