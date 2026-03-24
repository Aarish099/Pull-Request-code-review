# AI Code Review Bot for GitHub

This project connects the Google Gemini API to your GitHub repository. The bot fetches pull requests, reviews code changes, and posts suggestions directly to GitHub.

## Prerequisites

1. **Python 3.x** installed on your system.
2. **Google Gemini API Key**.
   - Get your free API key from [Google AI Studio](https://aistudio.google.com/).

## Setup Instructions

1. **Install Python Dependencies:**
   Install required Python packages utilizing the `requirements.txt` file (you may wish to do this in a virtual environment):
   ```bash
   pip install -r requirements.txt
   ```

2. **Create a GitHub Personal Access Token:**
   Your script needs permission to read pull requests and post comments. Navigate to:
   - `GitHub → Settings → Developer Settings → Personal Access Tokens`
   - Create a token (classic or fine-grained) with the `repo` and `pull_requests` permissions.

3. **Configure Environment Variables:**
   - Copy the `.env.example` file and rename it to `.env`:
   - Fill in your details:
     ```env
     GITHUB_TOKEN="your_github_token_here"
     REPO_OWNER="your_username_or_organization"
     REPO_NAME="your_repo_name"
     GEMINI_API_KEY="your_gemini_api_key_here"
     ```

## Usage

Simply run the main script:
```bash
python main.py
```

The script will:
- Iterate through all active pull requests in the configured repository.
- Fetch the diff patch for each file changed.
- Call the Gemini API to analyze the code diff.
- Post a comment with the AI suggestions back to the pull request as the user who authenticated the access token.
