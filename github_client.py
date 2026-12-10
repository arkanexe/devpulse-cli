from datetime import UTC, datetime

import requests

from models import DevPulseError, RateLimitError, RepoNotFoundError, RepoPulse


class GitHubClient:
    def __init__(self, timeout: int = 15, token: str | None = None) -> None:
        self.base_url = "https://api.github.com"
        self.timeout = timeout
        self.headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "devpulse-cli",
        }

        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def _classify_status(self, days_since_push: int) -> str:
        if days_since_push <= 30:
            return "ACTIVE"
        if days_since_push <= 90:
            return "SLOW"
        return "STALE"

    def fetch_repo(self, repo_name: str) -> RepoPulse:
        if "/" not in repo_name:
            raise DevPulseError(
                f"Invalid repository '{repo_name}'. Expected 'owner/repo' (e.g. 'tiangolo/fastapi')."
            )
        try:
            response = requests.get(
                url=f"{self.base_url}/repos/{repo_name}",
                headers=self.headers,
                timeout=self.timeout,
            )

        except requests.RequestException as err:
            raise DevPulseError(f"Network error fetching '{repo_name}': {err}") from err

        code = response.status_code

        if code == 404:
            raise RepoNotFoundError("Repo Not Found")
        if code in (403, 429):
            raise RateLimitError("Rate limit hit")
        if code == 401:
            raise DevPulseError("Unauthorized — check your API token")
        if code >= 400:
            raise DevPulseError(f"API error (HTTP {code})")

        data = response.json()
        pushed_at = data["pushed_at"].replace("Z", "+00:00")
        pushed_dt = datetime.fromisoformat(pushed_at)
        since_push = max(0, (datetime.now(UTC) - pushed_dt).days)

        repo = data["full_name"]
        language = data.get("language") or "Unknown"
        stars = data["stargazers_count"]
        forks = data["forks_count"]
        open_issues = data["open_issues_count"]
        last_pushed = pushed_at
        days_since_push = since_push
        status = self._classify_status(days_since_push)

        return RepoPulse(
            repo,
            language,
            stars,
            forks,
            open_issues,
            last_pushed,
            days_since_push,
            status,
        )
