import csv
import json
from dataclasses import asdict
from pathlib import Path

from models import DevPulseError, RepoPulse


class ReportExporter:
    def export_json(self, results: list[RepoPulse], output_path: Path) -> Path:
        rows = self._prepare_rows(results)

        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)

            with output_path.open("w", encoding="utf-8") as file:
                json.dump(rows, file, indent=2)
        except OSError as err:
            raise DevPulseError(
                f"Failed to write JSON to {output_path}: {err}"
            ) from err
        return output_path

    def export_csv(self, results: list[RepoPulse], output_path: Path) -> Path:
        rows = self._prepare_rows(results)
        headers = list(rows[0].keys())
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)

            with output_path.open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=headers)
                writer.writeheader()
                writer.writerows(rows)
        except OSError as err:
            raise DevPulseError(
                f"Failed to write CSV to {output_path}: {err}"
            ) from err

        return output_path

    def _prepare_rows(self, results: list[RepoPulse]) -> list[dict[str, object]]:
        if not results:
            raise DevPulseError("No result found")

        return [asdict(result) for result in results]
