import requests, yacontest, json, google_sheets, pandas, gspread, argparse
from google.oauth2.service_account import Credentials
from openpyxl.utils.cell import get_column_letter
from dotenv import load_dotenv
import os

load_dotenv()

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--token", help="OAuth token (or from .env)")
    parser.add_argument("--table_name", required=True, help="Google Sheets name")
    parser.add_argument("--participants", type=int, required=True, help="Expected number of participants")
    parser.add_argument("--contest_id", type=int, required=True, help="Yandex Contest ID")
    parser.add_argument("--bonus", type=int, required=True, help="1, if bonusProblems are in the contest")
    parser.add_argument("--contest_name", required=True, help="Sheet name (contest label)")
    parser.add_argument("--monitor", default="ACM", help="Поставьте IOI если есть частиные баллы")
    parser.add_argument("--points", type=int, default=450, help="По скольким баллам нормировка для оценки 10")
    return parser.parse_args()

def run(token, table_name, participantsNum, contest_id, monitor_type, is_bonus, max_points, contest_name):
    web = "https://api.contest.yandex.net/api/public/v2/"

    response = yacontest.get_standings(contest_id, participantsNum, web, token).json()

    with open('output.json', 'w', encoding='utf-8') as f:
        json.dump(response, f, ensure_ascii=False, indent=4)

    factParticipantsNum = len(response['rows'])
    problemNum = len(response['titles'])

    values = []

    columns = ['displayedName', 'loginName']
    bonusProblem = 0

    for i in range(problemNum):
        if '*' in response['titles'][i]['title']:
            bonusProblem += 1
        columns.append(response['titles'][i]['title'] + ". " + response['titles'][i]['name'])

    values.append(columns)

    basicProblem = len(columns) - 2 - bonusProblem

    for i in range(factParticipantsNum):
        participantResult = []
        participantResult.append(response['rows'][i]['participantInfo']['name'])
        participantResult.append(response['rows'][i]['participantInfo']['login'])
        for j in range(problemNum):
            if response['rows'][i]["problemResults"][j]["status"] == "ACCEPTED":
                if monitor_type == "IOI":
                    participantResult.append(int(response['rows'][i]["problemResults"][j]["score"]))
                elif monitor_type == "ACM":
                    participantResult.append(1)
                else:
                    raise Exception
            else:
                participantResult.append(0)

        values.append(participantResult)
        

    df = pandas.DataFrame(values[1:], columns=values[0])

    start_column_num_basic = get_column_letter(6)
    end_column_num_basic = get_column_letter(6 + basicProblem - 1)
    start_column_num_bonus = get_column_letter(6 + basicProblem)
    end_column_num_bonus = get_column_letter(6 + problemNum - 1)

    df.insert(2, 'basicProblems', [
        f"=SUM({start_column_num_basic}{i+2}:{end_column_num_basic}{i+2})"
        for i in range(len(df))
    ])

    df.insert(3, 'bonusProblems', [0 for i in range(len(df))])

    if monitor_type == "ACM":
        df.insert(4, 'Mark', [
        f"={get_column_letter(df.columns.get_loc('basicProblems') + 1)}{i+2} / {basicProblem} * 10"
        for i in range(len(df))
        ])
    elif monitor_type == "IOI":
        df.insert(4, 'Mark', [
        f"={get_column_letter(df.columns.get_loc('basicProblems') + 1)}{i+2} / {max_points} * 10"
        for i in range(len(df))
        ])

    if is_bonus:
        df['bonusProblems'] = [f"=SUM({start_column_num_bonus}{i+2}:{end_column_num_bonus}{i+2})" for i in range(len(df))]

    df.to_excel("out.xlsx", index=False)

    google_sheets.send_data_with_formulas(df, table_name, sheetName = contest_name)

if __name__ == "__main__":
    args = parse_args()

    run(
        token = args.token or os.getenv("YANDEX_OAUTH_TOKEN"),
        table_name = args.table_name,
        participantsNum = args.participants,
        contest_id = args.contest_id,
        monitor_type = args.monitor,
        is_bonus = args.bonus,
        max_points = args.points,
        contest_name = args.contest_name
    )