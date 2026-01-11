import gspread
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

def send_data_with_formulas(df, spreadsheetName, sheetName="NewSheet", rows=500, cols=100, start="A1"):
    values = [df.columns.tolist()] + df.values.tolist()
    SCOPES = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
    spreadsheet_id = None

    client = gspread.authorize(creds)
    spreadsheet = client.open(spreadsheetName)
    spreadsheet_id = spreadsheet.id

    try:
        worksheet = spreadsheet.add_worksheet(title=sheetName, rows=str(rows), cols=str(cols))
    except gspread.exceptions.APIError:
        worksheet = spreadsheet.worksheet(sheetName)

    service = build("sheets", "v4", credentials=creds)
    body = {
        "valueInputOption": "USER_ENTERED",
        "data": [
            {
                "range": f"{sheetName}!{start}",
                "majorDimension": "ROWS",
                "values": values
            }
        ]
    }

    service.spreadsheets().values().batchUpdate(
        spreadsheetId=spreadsheet_id,
        body=body
    ).execute()



