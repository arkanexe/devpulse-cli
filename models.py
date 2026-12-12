from dataclasses import dataclass


@dataclass
class RepoPulse:
    repo: str
    language: str
    stars: int
    forks: int
    open_issues: int
    last_pushed: str
    days_since_push: int
    status: str


class DevPulseError(Exception):
    pass


class RepoNotFoundError(DevPulseError):

    def __init__(self, repo_name:str) -> None:
        self.repo = repo_name
        message = f"{self.repo} Repo Not Found"
        super().__init__(message)


class RateLimitError(DevPulseError):
    pass
