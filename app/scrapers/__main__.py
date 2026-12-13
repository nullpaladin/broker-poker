"""List the scraper slugs, to copy into the "Only these sites" developer option:

python -m app.scrapers            every slug
python -m app.scrapers data       slugs or domains containing "data"
"""

import sys

from app.scrapers import registry


def main(argv: list[str]) -> int:
    wanted = argv[1].lower() if len(argv) > 1 else ""
    for info in registry.all_scrapers():
        if wanted in info.slug.lower() or wanted in info.display_name.lower():
            print(f"{info.slug}\t{info.display_name}\t{info.status}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
