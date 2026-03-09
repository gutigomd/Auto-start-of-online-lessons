# AutoClassJoiner

An automated Python script that checks your Google Calendar for upcoming classes and automatically joins Google Meet or Zoom meetings.

## Features
- **Google Calendar API Integration**: No screen scraping, highly reliable.
- **Auto-Join**: Opens meeting links in your default browser automatically.
- **Smart Logic**: Prevents opening the same link twice.
- **Logging**: Keeps a `bot_logs.log` file so you can debug any issues.

## Setup Instructions

1. **Get Google Credentials**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/).
   - Create a new project.
   - Enable **Google Calendar API**.
   - Create **OAuth 2.0 Client IDs** (Choose "Desktop app").
   - Download the JSON file, rename it to `credentials.json`, and place it in the project root.

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt