# GitHub Repository Migration Script

This script automates the process of migrating all repositories from a source GitHub user to a destination GitHub user. It fetches all public repositories from the source user, creates corresponding repositories on the destination user's account, and mirrors the git history.

## Prerequisites

- Python 3.x
- A GitHub Personal Access Token (PAT) with `repo` scope (to create repositories and push code).

## Setup

1.  **Install Dependencies**

    Install the required Python packages using pip:

    ```bash
    pip install -r requirements.txt
    ```

2.  **Configure GitHub Token**

    You must export your GitHub Personal Access Token as an environment variable. This token is used to authenticate with the GitHub API to create repositories and push the code.

    You can generate a new token here: [https://github.com/settings/tokens](https://github.com/settings/tokens)

    ```bash
    export GITHUB_TOKEN='your_github_pat_here'
    ```

    *Note: Ensure your token has the `repo` (Full control of private repositories) scope selected if you are dealing with private repos, or at least `public_repo` for public ones.*

## Usage

Run the script using Python, providing the source and destination usernames as arguments:

```bash
python3 migrate_repos.py <source_user> <dest_user>
```

Example:

```bash
python3 migrate_repos.py wondee markuswondrak
```

## How it Works

1.  **Fetch Repositories**: The script queries the GitHub API to list all public repositories for the source user (e.g., `wondee`).
2.  **Create Repositories**: For each repository found, it attempts to create a new repository with the same name and description on the authenticated user's account (e.g., `markuswondrak`).
    *   If the repository already exists, it skips creation and proceeds to the push step.
3.  **Mirror Push**:
    *   It performs a `git clone --mirror` of the source repository to a temporary local folder.
    *   It performs a `git push --mirror` to the new destination repository.
    *   It cleans up the temporary local folder.

