import datetime
import logging
import os
import schedule
import time
import webbrowser
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

# Setup logging to file for easier debugging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='bot_logs.log'
)

class ClassAutomationBot:
    SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

    def __init__(self):
        self.creds = None
        self.last_opened_link = None
        self._authenticate()
        self.service = build('calendar', 'v3', credentials=self.creds)

    def _authenticate(self):
        """Handle OAuth2 authentication flow."""
        if os.path.exists('token.json'):
            self.creds = Credentials.from_authorized_user_file('token.json', self.SCOPES)
        
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                # Requires credentials.json from Google Cloud Console
                flow = InstalledAppFlow.from_client_secrets_file('credentials.json', self.SCOPES)
                self.creds = flow.run_local_server(port=0)
            with open('token.json', 'w') as token:
                token.write(self.creds.to_json())

    def get_upcoming_event(self):
        """Fetch the next event from the primary calendar."""
        now = datetime.datetime.utcnow().isoformat() + 'Z'
        try:
            events_result = self.service.events().list(
                calendarId='primary', 
                timeMin=now, 
                maxResults=1,
                singleEvents=True, 
                orderBy='startTime'
            ).execute()
            events = events_result.get('items', [])
            return events[0] if events else None
        except Exception as e:
            logging.error(f"Failed to fetch events: {e}")
            return None

    def join_meeting(self):
        """Main job to be scheduled."""
        event = self.get_upcoming_event()
        
        if not event:
            return

        link = event.get('hangoutLink') or event.get('location')
        
        # Check if we already opened this link recently to avoid spamming
        if link and link != self.last_opened_link:
            start_time = event['start'].get('dateTime', event['start'].get('date'))
            logging.info(f"Joining class: {event['summary']} at {start_time}")
            
            webbrowser.open(link)
            self.last_opened_link = link
        elif not link:
            logging.warning(f"Event '{event['summary']}' has no meeting link.")

# Initialize Bot
bot = ClassAutomationBot()

# Schedule the check to run every 5 minutes
schedule.every(5).minutes.do(bot.join_meeting)

if __name__ == "__main__":
    logging.info("Class Automation Bot started successfully.")
    while True:
        try:
            schedule.run_pending()
            time.sleep(1)
        except Exception as e:
            logging.critical(f"Critical system error: {e}")
            time.sleep(60) # Wait a minute before retrying after a crash