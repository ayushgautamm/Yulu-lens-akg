import os
from fastapi import FastAPI, Request, BackgroundTasks
import uvicorn
from groq import Groq
from github_utils import get_installation_token, get_pr_diff, post_comment
from db import track_usage

app = FastAPI()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def get_system_prompt():
    path = "system_prompt.txt"
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()
    return "You are an expert software engineer. Review the following code diff and provide constructive, brief feedback pointing out bugs or optimizations if any."

def review_pr(installation_id: str, repo_name: str, pr_number: int, sender: str):
    token = get_installation_token(installation_id)
    diff = get_pr_diff(token, repo_name, pr_number)
    
    completion = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": get_system_prompt()},
            {"role": "user", "content": f"Review this diff:\n\n{diff}"}
        ]
    )

    review = completion.choices[0].message.content
    post_comment(token, repo_name, pr_number, f"### 🤖 AI Code Review for @{sender}\n\n{review}")

@app.post("/webhook")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    event = request.headers.get("X-GitHub-Event")
    payload = await request.json()

    if "installation" not in payload:
        return {"status": "ignored"}

    if event == "pull_request" and payload["action"] in ["opened", "synchronize"]:
        installation_id = payload["installation"]["id"]
        pr_number = payload["pull_request"]["number"]
        repo_name = payload["repository"]["full_name"]
        sender = payload["sender"]["login"]

        track_usage(installation_id, sender)
        background_tasks.add_task(review_pr, installation_id, repo_name, pr_number, sender)

    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("bot:app", host="0.0.0.0", port=8000, reload=True)