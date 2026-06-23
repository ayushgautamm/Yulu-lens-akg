import os
import jwt
import time
import httpx
from dotenv import load_dotenv

load_dotenv()

APP_ID = os.getenv("GITHUB_APP_ID")
KEY_PATH = os.getenv("GITHUB_PRIVATE_KEY_PATH")

# Read key from your local pem file
with open(KEY_PATH, "r") as key_file:
    PRIVATE_KEY = key_file.read()

def get_installation_token(installation_id: int) -> str:
    now = int(time.time())
    payload = {"iat": now, "exp": now + (10 * 60), "iss": APP_ID}
    encoded_jwt = jwt.encode(payload, PRIVATE_KEY, algorithm="RS256")
    
    headers = {
        "Authorization": f"Bearer {encoded_jwt}",
        "Accept": "application/vnd.github.v3+json"
    }
    url = f"https://api.github.com/app/installations/{installation_id}/access_tokens"
    response = httpx.post(url, headers=headers)
    return response.json()["token"]
    
def get_pr_diff(token: str, repo_full_name: str, pr_number: int) -> str:
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.v3.diff"
    }
    response = httpx.get(url, headers=headers)
    return response.text

def post_comment(token: str, repo_full_name: str, issue_number: int, body: str):
    url = f"https://api.github.com/repos/{repo_full_name}/issues/{issue_number}/comments"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    httpx.post(url, headers=headers, json={"body": body})