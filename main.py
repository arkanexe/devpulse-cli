import argparse
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from exporter import ReportExporter
from github_client import GitHubClient
from models import DevPulseError, RateLimitError, RepoNotFoundError, RepoPulse

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def parse_arg() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="DevPulse CLI Tool For Checking Your Repo Health"
    )
    parser.add_argument("repos", nargs="+")
    parser.add_argument("--format", choices=["csv", "json"], default="json")
    parser.add_argument("--output", default=None)
    parser.add_argument("--sort", choices=["stars", "issues", "recent"], default=None)

    return parser.parse_args()


def main() -> int:
    args = parse_arg()
    load_dotenv()
    token = os.getenv("GITHUB_TOKEN")

    if not token:
        logger.warning("No github token found in the .env")

    client = GitHubClient(token=token)
    results: list[RepoPulse] = []
    for repo_name in args.repos:
        try:
            pulse = client.fetch_repo(repo_name)
            results.append(pulse)
        except RepoNotFoundError as err:
            logger.warning(err)
        except RateLimitError as err:
            logger.error(err)
            break
        except DevPulseError as err:
            logger.error(err)
            continue

    if not results:
        logger.error("Results Not Found")
        return 1

    if args.sort == "stars":
        results = sorted(results, key=lambda s: s.stars, reverse=True)
    elif args.sort == "recent":
        results = sorted(results, key=lambda s: s.days_since_push, reverse=False)
    elif args.sort == "issues":
        results = sorted(results, key=lambda result: result.open_issues, reverse=True)

    for pulse in results:
        print(
            f"{pulse.repo} | {pulse.language} | Stars: {pulse.stars} | Issues: {pulse.open_issues} | Last Push: {pulse.days_since_push}d ago | {pulse.status}"
        )

    output_path = Path(args.output or f"exports/devpulse.{args.format}")
    exporter = ReportExporter()

    try:
        if args.format == "csv":
            saved_path = exporter.export_csv(results, output_path)
        else:
            saved_path = exporter.export_json(results, output_path)
    except DevPulseError as err:
        logger.error(err)
        return 1

    logger.info(f"Saved {saved_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
