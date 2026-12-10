"""Convert an inventory CSV to JSON."""

import argparse
import csv
import json
from pathlib import Path
import tempfile


def read_items(source: Path) -> list[dict]:
    with source.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["name", "quantity"]:
            raise ValueError("CSV requires name and quantity columns")
        items = []
        for number, row in enumerate(reader, 2):
            name = (row["name"] or "").strip()
            try:
                quantity = int(row["quantity"] or "")
            except ValueError as error:
                raise ValueError(f"line {number} requires a whole number quantity") from error
            if not name or quantity < 0 or None in row:
                raise ValueError(f"line {number} requires a name and a nonnegative quantity")
            items.append({"name": name, "quantity": quantity})
        return items


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, help="Write to a file instead of stdout")
    args = parser.parse_args()
    temporary = None
    try:
        if args.output and args.source.resolve() == args.output.resolve():
            raise ValueError("choose a separate output path")
        result = json.dumps(read_items(args.source), indent=2) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                dir=args.output.parent, mode="w", encoding="utf-8", delete=False,
            ) as handle:
                temporary = Path(handle.name)
                handle.write(result)
            temporary.replace(args.output)
        else:
            print(result, end="")
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
