import requests
import os
import json
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
REPO_OWNER = os.getenv("REPO_OWNER")
REPO_NAME = os.getenv("REPO_NAME")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GITHUB_TOKEN or not REPO_OWNER or not REPO_NAME or not GEMINI_API_KEY:
    print("Error: Missing required environment variables. Please check your .env file.")
    exit(1)

genai.configure(api_key=GEMINI_API_KEY)

headers = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

def get_pull_requests():
    """Fetches a list of active pull requests for the repository."""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/pulls"
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f"Error fetching pull requests: {response.status_code}")
        try:
            print(response.json())
        except ValueError:
            print(response.text)
        return []
        
    return response.json()

def get_pr_files(pr_number):
    """Fetches the diff patch of files changed in a specific pull request."""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/pulls/{pr_number}/files"
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f"Error fetching files for PR #{pr_number}: {response.status_code}")
        try:
            print(response.json())
        except ValueError:
            print(response.text)
        return []
        
    return response.json()

def analyze_code(code_patch):
    """Analyzes code changes using the Gemini API."""
    prompt = f"""
You are an expert software engineer performing a code review.
Analyze the following code changes and suggest improvements,
possible bugs, performance issues, and style improvements.

Code Changes:
{code_patch}

Provide clear suggestions.
"""
    
    try:
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Exception while connecting to Gemini API: {e}")
        return "Failed to analyze code due to an API error."

def post_comment(pr_number, comment):
    """Posts the AI review as an issue comment on the Pull Request."""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/issues/{pr_number}/comments"
    data = {
        "body": f"AI Code Review Suggestions:\n\n{comment}"
    }
    
    response = requests.post(url, headers=headers, json=data)
    
    if response.status_code == 201:
        print(f"Successfully posted review on PR #{pr_number}")
    else:
        print(f"Error posting comment on PR #{pr_number}: {response.status_code}")
        try:
            print(response.json())
        except ValueError:
            print(response.text)

def main():
    print(f"Fetching active pull requests for {REPO_OWNER}/{REPO_NAME}...")
    prs = get_pull_requests()
    
    if not prs:
        print("No active pull requests found or error occurred.")
        return
        
    for pr in prs:
        pr_number = pr["number"]
        print(f"\nProcessing PR #{pr_number}: {pr.get('title', 'Unknown Title')}")
        
        files = get_pr_files(pr_number)
        
        if not files:
            print(f"No files changed in PR #{pr_number}.")
            continue
            
        for file in files:
            filename = file.get("filename")
            patch = file.get("patch")
            
            if not patch:
                print(f"No patch available for {filename}, skipping.")
                continue
                
            print(f"Analyzing {filename}...")
            review = analyze_code(patch)
            
            formatted_review = f"### Review for `{filename}`\n\n{review}"
            post_comment(pr_number, formatted_review)
            
    print("\nProcess completed.")

if __name__ == "__main__":
    main()
