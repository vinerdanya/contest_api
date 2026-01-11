import requests

def get_problems(contestId, main_contest_url, token):
    url = main_contest_url + f"contests/{contestId}/problems"
    head = {
        'accept': 'application/json', 
        'Authorization': token 
    }
    return requests.get(url, headers=head)

def get_submissions(contestId: int, pageSize: int, main_contest_url, token):
    url = main_contest_url + f"contests/{contestId}/submissions"
    head = {
        'accept': 'application/json', 
        'Authorization': token 
    }

    parameters = {
        'page': 1,
        'pageSize': pageSize
    }
    return requests.get(url, headers=head, params=parameters)


def get_standings(contestId: int, pageSize: int, main_contest_url, token):
    url = main_contest_url + f"contests/{contestId}/standings"
    head = {
        'accept': 'application/json', 
        'Authorization': token 
    }

    parameters = {
        'page': 1,
        'pageSize': pageSize
    }
    return requests.get(url, headers=head, params=parameters)