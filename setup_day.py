import argparse
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "day00"
FIRST_DAY = 1
LAST_DAY = 25


def next_day() -> int:
    for day in range(FIRST_DAY, LAST_DAY + 1):
        if not (ROOT / f"day{day:02d}").exists():
            return day
    raise SystemExit("All day directories from day01 to day25 already exist.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create an Advent of Code day from day00.")
    parser.add_argument(
        "day",
        nargs="?",
        type=int,
        help="day number to create (1-25); defaults to the first missing day",
    )
    args = parser.parse_args()

    day = args.day if args.day is not None else next_day()
    if not FIRST_DAY <= day <= LAST_DAY:
        parser.error(f"day must be between {FIRST_DAY} and {LAST_DAY}")

    destination = ROOT / f"day{day:02d}"
    if destination.exists():
        raise SystemExit(f"{destination.name} already exists; refusing to overwrite it.")
    if not TEMPLATE.is_dir():
        raise SystemExit(f"Template directory not found: {TEMPLATE}")

    shutil.copytree(TEMPLATE, destination)
    print(f"Created {destination.name} from {TEMPLATE.name}.")


if __name__ == "__main__":
    main()
