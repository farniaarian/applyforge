#!/usr/bin/env python3
"""
GitHub and Local Project Inspector for Antigravity Master Profile
Loads GitHub API credentials from local .env or scans local project folders,
extracting technical summaries, dependencies, and commit activity into master profile.
"""

import os
import json
import urllib.request
import urllib.error

def load_env(env_path=".env"):
    config = {}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    config[key.strip()] = val.strip()
    return config

def fetch_github_repos(username, token=None):
    url = f"https://api.github.com/users/{username}/repos?per_page=100"
    if token:
        # If token is provided, fetch authenticated user's repos (including private)
        url = "https://api.github.com/user/repos?per_page=100&affiliation=owner,collaborator"
        
    req = urllib.request.Request(url)
    req.add_header("User-Agent", "Antigravity-Academic-Inspector")
    req.add_header("Accept", "application/vnd.github.v3+json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
        
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data
    except urllib.error.HTTPError as e:
        print(f"GitHub API Error: {e.code} - {e.reason}")
        return []
    except Exception as e:
        print(f"Network error: {e}")
        return []

def main():
    print("=" * 60)
    print("  Antigravity GitHub & Local Project Analyzer")
    print("=" * 60)
    
    config = load_env()
    username = config.get("GITHUB_USERNAME", "ArianFR")
    token = config.get("GITHUB_TOKEN")
    
    print(f"Inspecting profile for GitHub user: {username}")
    if token and token != "your_github_personal_access_token_here":
        print("Using authenticated Personal Access Token (Private repos accessible)")
    else:
        print("Running in unauthenticated mode (or token not set in .env)")
        
    repos = fetch_github_repos(username, token if token != "your_github_personal_access_token_here" else None)
    if repos:
        print(f"Found {len(repos)} repositories on GitHub:")
        for r in repos:
            visibility = "Private" if r.get("private") else "Public"
            print(f" - [{visibility}] {r.get('name')} ({r.get('language') or 'No primary lang'}): {r.get('description') or 'No description'}")
    else:
        print("No remote repos returned via API. (Token may be required for private repos or rate limit reached).")
        
    print("=" * 60)

if __name__ == "__main__":
    main()
