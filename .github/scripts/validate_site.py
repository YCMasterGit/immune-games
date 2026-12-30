#!/usr/bin/env python3
"""Validate the immune-games static site before GitHub Pages deployment."""
import hashlib
import json
import re
import sys
from pathlib import Path

EXPECTED = [
    ("epitope", "表位"),
    ("inflammation", "炎症风暴"),
    ("germinal-center", "生发中心"),
    ("organ-frontline", "器官前线"),
    ("immune-command", "免疫指挥"),
]
VER_RE = re.compile(r"^v\d+\.\d+-v\d+$")


def fail(msg: str) -> None:
    print(f"[FAIL] {msg}")
    raise SystemExit(1)


def load_json(path: Path):
    if not path.is_file():
        fail(f"missing file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        fail(f"invalid JSON in {path}: {exc}")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    manifest = load_json(root / "games.json")
    site_version = load_json(root / "version.json")
    portal = (root / "index.html").read_text(encoding="utf-8")
    if not (root / ".nojekyll").is_file():
        fail("missing .nojekyll")

    for needle in ("MANIFEST", 'id="gameGrid"', 'id="boardList"', "games.json"):
        if needle not in portal:
            fail(f"portal index.html missing marker: {needle}")

    games = manifest.get("games")
    if not isinstance(games, list) or len(games) != 5:
        fail("games.json must contain exactly 5 games")
    if manifest.get("version") != site_version.get("version"):
        fail("games.json and version.json site version mismatch")
    if not VER_RE.match(str(manifest.get("version", ""))):
        fail("site version must follow vX.Y-vN")
    if manifest.get("generatedAt") != site_version.get("generatedAt"):
        fail("generatedAt mismatch between games.json and version.json")
    base_url = str(manifest.get("baseUrl", ""))
    if not base_url.startswith("https://") or not base_url.endswith("/"):
        fail("baseUrl must be an https URL ending with /")

    games.sort(key=lambda g: g.get("order", 0))
    passed = 0
    for idx, ((slug, name), game) in enumerate(zip(EXPECTED, games), start=1):
        if game.get("id") != slug or game.get("path") != f"{slug}/":
            fail(f"slot {idx}: expected id/path {slug}/, got {game.get('id')}/{game.get('path')}")
        if game.get("name") != name:
            fail(f"slot {idx}: expected name {name}, got {game.get('name')}")
        if game.get("order") != idx:
            fail(f"slot {idx}: order should be {idx}")
        version = str(game.get("version", ""))
        if not VER_RE.match(version):
            fail(f"{name}: bad version format {version!r}")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(game.get("updated", ""))):
            fail(f"{name}: bad updated date {game.get('updated')!r}")
        if not str(game.get("notes", "")).strip():
            fail(f"{name}: empty notes")

        folder = root / slug
        html_path = folder / "index.html"
        vjson_path = folder / "version.json"
        if not html_path.is_file():
            fail(f"{name}: missing {slug}/index.html")
        if not vjson_path.is_file():
            fail(f"{name}: missing {slug}/version.json")
        html = html_path.read_text(encoding="utf-8")
        vjson = load_json(vjson_path)
        if "<title" not in html or "viewport" not in html:
            fail(f"{name}: index.html missing title or viewport meta")
        if version not in html:
            fail(f"{name}: version {version} not found inside {slug}/index.html")
        if vjson.get("version") != version:
            fail(f"{name}: {slug}/version.json version {vjson.get('version')} != {version}")
        if vjson.get("name") != name:
            fail(f"{name}: version.json name mismatch")
        if any(k in html for k in ("__PUBLISH_PLACEHOLDER__",)):
            fail(f"{name}: placeholder left in index.html")
        external = re.findall(
            r"(?:src|href)\s*=\s*[\"'](?:https?:)?//[^\"']+|@import\s+url\([^)]+\)|url\(\s*[\"']?https?://[^)]+\)",
            html,
        )
        if external:
            fail(f"{name}: external resources found: {external[:3]}")
        if int(game.get("bytes", -1)) != html_path.stat().st_size:
            fail(f"{name}: bytes mismatch")
        if game.get("sha256") != sha256_file(html_path):
            fail(f"{name}: sha256 mismatch")
        if game.get("url") != base_url + f"{slug}/":
            fail(f"{name}: url must be {base_url + slug + '/'}")
        passed += 1

    print(f"[OK] validate_site: {passed}/5 games valid, site {manifest['version']} (built {manifest['generatedAt']})")


if __name__ == "__main__":
    main()
