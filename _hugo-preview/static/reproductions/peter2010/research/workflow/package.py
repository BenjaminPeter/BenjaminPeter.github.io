"""Package the offline companion once all its assets have been produced."""

import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    if not (args.site / "index.html").is_file():
        parser.error("The companion output must contain index.html.")
    args.archive.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=args.archive.parent, suffix=".zip", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        with ZipFile(temporary, "w", ZIP_DEFLATED) as archive:
            for file in sorted(args.site.rglob("*")):
                if file.is_file() and file.name != ".snakemake_timestamp":
                    archive.write(file, Path("peter2010-figure-compare") / file.relative_to(args.site))
        temporary.chmod(0o644)
        temporary.replace(args.archive)
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
