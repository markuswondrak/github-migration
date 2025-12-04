import os
import requests
import subprocess
import shutil
import sys
import argparse

# Configuration
GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN')

if not GITHUB_TOKEN:
    print("Error: GITHUB_TOKEN environment variable is not set.")
    print("Please export your GitHub Personal Access Token:")
    print("export GITHUB_TOKEN='your_token_here'")
    sys.exit(1)

HEADERS = {
    'Authorization': f'token {GITHUB_TOKEN}',
    'Accept': 'application/vnd.github.v3+json'
}

def get_all_repos(user):
    """Fetches all public repositories for a given user."""
    repos = []
    page = 1
    while True:
        url = f'https://api.github.com/users/{user}/repos?per_page=100&page={page}'
        response = requests.get(url, headers=HEADERS)
        if response.status_code != 200:
            print(f"Error fetching repos for {user}: {response.status_code} {response.text}")
            break
        
        data = response.json()
        if not data:
            break
        
        repos.extend(data)
        page += 1
    return repos

def create_repo(repo_name, description, private):
    """Creates a new repository for the authenticated user."""
    url = 'https://api.github.com/user/repos'
    data = {
        'name': repo_name,
        'description': description,
        'private': private
    }
    response = requests.post(url, json=data, headers=HEADERS)
    if response.status_code == 201:
        print(f"Successfully created repository: {repo_name}")
        return True
    elif response.status_code == 422:
        print(f"Repository {repo_name} already exists on destination. Skipping migration.")
        return False
    else:
        print(f"Error creating repository {repo_name}: {response.status_code} {response.text}")
        return False

def migrate_repo(repo, dest_user):
    repo_name = repo['name']
    clone_url = repo['clone_url']
    description = repo['description']
    private = repo['private']
    
    print(f"--- Migrating {repo_name} ---")
    
    # 1. Create the repository on the destination
    if not create_repo(repo_name, description, private):
        print(f"Skipping {repo_name}.")
        return

    # 2. Clone the source repository (mirror)
    temp_dir = f"{repo_name}.git"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
        
    print(f"Cloning {clone_url}...")
    try:
        subprocess.check_call(['git', 'clone', '--mirror', clone_url, temp_dir])
    except subprocess.CalledProcessError:
        print(f"Failed to clone {repo_name}")
        return

    # 3. Push to the new repository
    dest_url = f"https://{GITHUB_TOKEN}@github.com/{dest_user}/{repo_name}.git"
    print(f"Pushing to {dest_url.replace(GITHUB_TOKEN, '***')}...")
    
    try:
        subprocess.check_call(['git', 'push', '--mirror', dest_url], cwd=temp_dir)
        print(f"Successfully migrated {repo_name}")
    except subprocess.CalledProcessError:
        print(f"Failed to push {repo_name}")
    finally:
        # 4. Cleanup
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

def main():
    parser = argparse.ArgumentParser(description='Migrate GitHub repositories.')
    parser.add_argument('source_user', help='Source GitHub username')
    parser.add_argument('dest_user', help='Destination GitHub username')
    args = parser.parse_args()

    print(f"Fetching repositories from {args.source_user}...")
    repos = get_all_repos(args.source_user)
    print(f"Found {len(repos)} repositories.")
    
    for repo in repos:
        migrate_repo(repo, args.dest_user)

if __name__ == "__main__":
    main()
