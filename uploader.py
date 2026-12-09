import os
from typing import Dict, List
from utils.github_api import GitHubAPI, GitHubAPIError
from agents.agent_factory import create_agents

class ProjectUploader:
    """Orchestrates the preparation and uploading of project content to GitHub."""

    def __init__(self, github_token: str, username: str) -> None:
        """
        Initializes the ProjectUploader.

        :param github_token: GitHub Personal Access Token.
        :param username: GitHub username.
        """
        self.gh_api = GitHubAPI(github_token, username)
        self.username = username

    def prepare_payloads(self) -> Dict[str, bytes]:
        """
        Prepares standard content payloads including generated agents,
        dummy Swiggy source code, and beginner programs.

        :return: A dictionary mapping repo file paths to binary contents.
        """
        payload = {}

        # 1. Prepare Agents
        agents = create_agents()
        for agent in agents:
            metadata = agent.get_metadata()
            filename = f"agents/{metadata['name'].lower()}_config.json"
            content = f'{{"name": "{metadata["name"]}", "persona": "{metadata["persona"]}"}}'
            payload[filename] = content.encode('utf-8')

        # 2. Prepare Swiggy Clone Source (Mock)
        payload['swiggy_clone/app.py'] = b"print('Hello Swiggy Clone')"
        payload['swiggy_clone/README.md'] = b"# Swiggy Clone Project"

        # 3. Prepare Beginner Programs
        payload['beginner_programs/hello.py'] = b"print('Hello, World!')"
        payload['beginner_programs/factorial.py'] = b"""
def factorial(n):
    return 1 if n == 0 else n * factorial(n - 1)
print(factorial(5))
"""

        return payload

    def upload_project(self, repo_name: str, description: str = "") -> None:
        """
        Creates repository and uploads all content payloads.

        :param repo_name: Name of the GitHub repository to create.
        :param description: Description of the repository.
        """
        try:
            print(f"Creating repository: {repo_name}...")
            self.gh_api.create_repository(repo_name, description)
            print(f"Repository '{repo_name}' created successfully.")

            payloads = self.prepare_payloads()

            for path, content in payloads.items():
                print(f"Uploading file: {path}...")
                self.gh_api.push_file(
                    repo_name=repo_name,
                    path=path,
                    content=content,
                    message=f"Upload initial content: {path}"
                )
            print("Successfully uploaded all content.")

        except GitHubAPIError:
            raise


def run_uploader() -> None:
    """Loads environment configuration and runs the project upload."""
    token = os.getenv("GITHUB_TOKEN")
    username = os.getenv("GITHUB_USERNAME")

    if not token or not username:
        raise GitHubAPIError(
            "GITHUB_TOKEN and GITHUB_USERNAME environment variables must be set"
        )

    repo_name = os.getenv("GITHUB_REPOSITORY", "ai-agents-app-showcase")
    description = os.getenv(
        "GITHUB_REPOSITORY_DESCRIPTION",
        "Demo project containing AI agents, Swiggy clone, and coding examples.",
    )

    uploader = ProjectUploader(token, username)
    uploader.upload_project(repo_name=repo_name, description=description)


if __name__ == "__main__":
    # Example usage (requires environment variables for security)
    import sys

    TOKEN = os.getenv("GITHUB_TOKEN")
    USERNAME = os.getenv("GITHUB_USERNAME")

    if not TOKEN or not USERNAME:
        print("Error: GITHUB_TOKEN and GITHUB_USERNAME environment variables must be set.")
        sys.exit(1)

    uploader = ProjectUploader(TOKEN, USERNAME)
    uploader.upload_project(
        repo_name="ai-agents-app-showcase",
        description="Demo project containing AI agents, Swiggy clone, and coding examples."
    )