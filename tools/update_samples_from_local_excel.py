import argparse
import csv
import json
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote

from openpyxl import load_workbook


REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "local_sample_sync_config.json"
OUTPUT_CSV = REPO_ROOT / "samples.csv"
VIEWER_BASE_URL = (
    "https://afr75-afk.github.io/SedimentSampleManagement/viewer.html?id="
)
CSV_FIELDS = [
    "Sample ID",
    "Hyperlink",
    "QR Code",
    "Sample Location",
    "Storage Location",
    "Sample Date",
    "Quantity",
]
HEADER_ALIASES = {
    "sample id": "Sample ID",
    "hyperlink": "Hyperlink",
    "viewerurl": "Hyperlink",
    "viewer url": "Hyperlink",
    "qr code": "QR Code",
    "sample location": "Sample Location",
    "plant location": "Sample Location",
    "storage location": "Storage Location",
    "location": "Storage Location",
    "sample date": "Sample Date",
    "date received": "Sample Date",
    "datereceived": "Sample Date",
    "quantity": "Quantity",
}


def run_git(args: list[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=check,
    )


def to_string(value) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return str(value).strip()


def normalize_headers(headers) -> list[str]:
    normalized = []
    for header in headers:
        cleaned = to_string(header).lstrip("\ufeff")
        normalized.append(HEADER_ALIASES.get(cleaned.lower(), cleaned))
    return normalized


def workbook_to_csv(workbook_path: Path, output_path: Path, sheet_name: str = "") -> int:
    if not workbook_path.is_file():
        raise RuntimeError(f"Workbook not found: {workbook_path}")

    workbook = load_workbook(workbook_path, data_only=True, read_only=True)
    records = []
    try:
        if sheet_name:
            if sheet_name not in workbook.sheetnames:
                available = ", ".join(workbook.sheetnames)
                raise RuntimeError(
                    f"Sheet '{sheet_name}' not found. Available sheets: {available}"
                )
            worksheet = workbook[sheet_name]
        else:
            worksheet = workbook[workbook.sheetnames[0]]

        headers = None
        for row in worksheet.iter_rows(values_only=True):
            values = [to_string(value) for value in row]
            if headers is None:
                if not any(values):
                    continue
                headers = normalize_headers(values)
                if "Sample ID" not in headers:
                    raise RuntimeError(
                        "The worksheet must include a 'Sample ID' column."
                    )
                continue

            if len(values) < len(headers):
                values.extend([""] * (len(headers) - len(values)))
            source = dict(zip(headers, values))
            sample_id = source.get("Sample ID", "").strip()
            if not sample_id:
                continue

            records.append({
                "Sample ID": sample_id,
                "Hyperlink": f"{VIEWER_BASE_URL}{quote(sample_id, safe='')}",
                "QR Code": "",
                "Sample Location": source.get("Sample Location", ""),
                "Storage Location": source.get("Storage Location", ""),
                "Sample Date": source.get("Sample Date", ""),
                "Quantity": source.get("Quantity", ""),
            })

        if headers is None:
            raise RuntimeError("The worksheet is empty.")
    finally:
        workbook.close()

    with output_path.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(records)

    return len(records)


def resolve_workbook_path(cli_path: str | None) -> Path:
    if cli_path:
        return Path(cli_path).expanduser()

    if CONFIG_PATH.is_file():
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        configured = str(config.get("workbook_path", "")).strip()
        if configured:
            return Path(configured).expanduser()

    raise RuntimeError(
        "No workbook path provided. Pass --workbook or create "
        "local_sample_sync_config.json from the example."
    )


def prepare_github_update() -> None:
    if run_git(["rev-parse", "--verify", "HEAD"], check=False).returncode != 0:
        raise RuntimeError(
            "This repository has no initial commit yet. Set up and push the "
            "repository before using the automatic update command."
        )

    status = run_git(["status", "--porcelain", "--untracked-files=no"])
    if status.stdout.strip():
        raise RuntimeError(
            "Tracked files have uncommitted changes. Commit or stash them "
            "before updating sample data."
        )

    pull = run_git(["pull", "--ff-only", "origin", "main"], check=False)
    if pull.returncode != 0:
        raise RuntimeError(pull.stderr.strip() or pull.stdout.strip() or "git pull failed")


def publish_github_update() -> bool:
    if run_git(["diff", "--quiet", "--", "samples.csv"], check=False).returncode == 0:
        return False

    run_git(["add", "--", "samples.csv"])
    run_git(["commit", "-m", "Update sediment samples from local workbook"])
    push = run_git(["push", "origin", "HEAD:main"], check=False)
    if push.returncode == 0:
        return True

    pull = run_git(["pull", "--ff-only", "origin", "main"], check=False)
    if pull.returncode != 0:
        raise RuntimeError(
            "Push failed, and pulling the latest main branch also failed: "
            f"{pull.stderr.strip() or pull.stdout.strip()}"
        )
    raise RuntimeError(
        "Push failed, likely because another update arrived first. The latest "
        "changes were pulled; rerun the update."
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export sediment sample locations from an Excel workbook."
    )
    parser.add_argument("--workbook", help="Path to the Excel sample workbook.")
    parser.add_argument(
        "--sheet", default="", help="Worksheet name; defaults to the first sheet."
    )
    parser.add_argument(
        "--export-only",
        action="store_true",
        help="Write samples.csv without pulling, committing, or pushing Git changes.",
    )
    args = parser.parse_args()

    workbook_path = resolve_workbook_path(args.workbook)
    if not args.export_only:
        prepare_github_update()

    count = workbook_to_csv(workbook_path, OUTPUT_CSV, args.sheet)
    print(f"Wrote {count} sample records to {OUTPUT_CSV}.")
    if args.export_only:
        return 0

    if publish_github_update():
        print("Updated GitHub. GitHub Pages will redeploy shortly.")
    else:
        print("No samples.csv changes detected. Nothing to push.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Sample export failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
