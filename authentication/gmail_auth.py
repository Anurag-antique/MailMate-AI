
import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Permission to read Gmail messages
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

# Locate the main project folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CREDENTIALS_FILE = os.path.join(BASE_DIR, "credentials.json")
TOKEN_FILE = os.path.join(BASE_DIR, "token.json")


def authenticate_gmail():

    credentials = None

    # Check whether an authentication token already exists
    if os.path.exists(TOKEN_FILE):
        credentials = Credentials.from_authorized_user_file(
            TOKEN_FILE, SCOPES
        )

    # Refresh expired credentials if possible
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    # Start Google login if authentication is required
    if not credentials or not credentials.valid:

        flow = InstalledAppFlow.from_client_secrets_file(
            CREDENTIALS_FILE, SCOPES
        )

        credentials = flow.run_local_server(port=0)

        # Save the token for future use
        with open(TOKEN_FILE, "w") as token:
            token.write(credentials.to_json())

    # Establish connection with Gmail API
    service = build("gmail", "v1", credentials=credentials)

    return service
