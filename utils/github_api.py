import base64
import requests
from typing import Dict, Any, Optional

class GitHubAPIError(Exception):
    """Custom exception for GitHub API errors."""
    pass

class GitHubAPI:
    """Handles communications with the GitHub API for repository operations."""

    BASE_URL = "https://api.github.com"

    def __init__(self, token: str, username: str) -> None:
        """
        Initializes the GitHubAPI instance.

        :param token: Personal access token for authentication.
        :param username: GitHub username.
        """
        self.username = username
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
        }

    def create_repository(self, repo_name: str, description: str = "") -> Dict[str, Any]:
        """
        Creates a new public repository.

        :param repo_name: Name of the repository to create.
        :param description: Description of the repository.
        :return: API response data for the created repository.
        :raises GitHubAPIError: If creation fails.
        """
        url = f"{self.BASE_URL}/user/repos"
        data = {
            "name": repo_name,
            "description": description,
            "private": False
        }
        try:
            response = requests.post(url, headers=self.headers, json=data)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise GitHubAPIError(f"Failed to create repository '{repo_name}': {e}") from e

    def push_file(self, repo_name: str, path: str, content: bytes, message: str) -> Dict[str, Any]:
        """
        Creates or updates a file in a repository.

        :param repo_name: Name of the repository.
        :param path: Destination path of the file in the repository.
        :param content: Binary content of the file.
        :param message: Commit message.
        :return: API response data for the file operation.
        :raises GitHubAPIError: If file push fails.
        """
        url = f"{self.BASE_URL}/repos/{self.username}/{repo_name}/contents/{path}"
        
        encoded_content = base64.b64encode(content).decode("utf-8")
        
        data = {
            "message": message,
            "content": encoded_content
        }

        # Check if file exists to get current sha for update
        try:
            get_response = requests.get(url, headers=self.headers)
            if get_response.status_code == 200:
                data["sha"] = get_response.json()["sha"]
        except requests.exceptions.RequestException:
            # Ignore error during GET; attempt to create file without sha
            pass

        try:
            put_response = requests.put(url, headers=self.headers, json=data)
            put_response.raise_for_status()
            return put_response.json()
        except requests.exceptions.RequestException as e:
            raise GitHubAPIError(f"Failed to push file '{path}' to '{repo_name}': {e}") from e