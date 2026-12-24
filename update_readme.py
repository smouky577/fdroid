"""Сменя реда „Последни версии“ в README на двата езика по индекса на F-Droid.

    python update_readme.py versions repo/index-v1.json   -> {"MediaStego": "1.9", ...}
    VERSIONS='{...}' python update_readme.py write README.md
"""

import json
import os
import re
import sys
from pathlib import Path

LINES = ("Последни версии в хранилището: ", "Latest versions in the repository: ")


def versions(index: str) -> dict[str, str]:
    data = json.loads(Path(index).read_text(encoding="utf-8"))
    names = {}
    for package in data["packages"]:
        meta = Path("metadata", f"{package}.yml").read_text(encoding="utf-8")
        name = re.search(r"^(?:Auto)?Name:\s*(.+?)\s*$", meta, re.M)
        names[package] = name.group(1).strip("'\"") if name else package
    return {
        names[package]: max(builds, key=lambda build: build["versionCode"])["versionName"]
        for package, builds in data["packages"].items()
    }


def rewrite(text: str, latest: dict[str, str]) -> str:
    """Подредбата в реда се пази; ново приложение се добавя накрая."""
    if not latest:
        raise SystemExit("Няма версии")
    for start in LINES:
        match = re.search(rf"^{re.escape(start)}(.*)$", text, re.M)
        if not match:
            raise SystemExit(f"В README няма ред „{start.strip()}“")
        order = [name for name in re.findall(r"([^,*]+?) \*\*[^*]+\*\*", match[1].replace(", ", ",")) if name in latest]
        order += [name for name in latest if name not in order]
        line = start + ", ".join(f"{name} **{latest[name]}**" for name in order) + "."
        text = text[: match.start()] + line + text[match.end() :]
    return text


if __name__ == "__main__":
    mode, path = sys.argv[1:]
    if mode == "versions":
        print(json.dumps(versions(path)))
    else:
        readme = Path(path)
        readme.write_bytes(rewrite(readme.read_bytes().decode("utf-8"), json.loads(os.environ["VERSIONS"])).encode("utf-8"))
