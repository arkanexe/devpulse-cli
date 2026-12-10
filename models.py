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
    pass


class RateLimitError(DevPulseError):
    pass

