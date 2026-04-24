"""
ER diyagramini Kroki.io uzerinden PNG ve SVG olarak render eder.
Kullanim:
    python scripts/render_er.py
Ciktilar:
    docs/er-diagram.png
    docs/er-diagram.svg
"""
from __future__ import annotations

import base64
import pathlib
import sys
import urllib.error
import urllib.request
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "er-diagram.mmd"
OUT_PNG = ROOT / "docs" / "er-diagram.png"
OUT_SVG = ROOT / "docs" / "er-diagram.svg"

CHEN_SRC = ROOT / "docs" / "er-diagram-chen.drawio"
CHEN_PNG = ROOT / "docs" / "er-diagram-chen.png"
CHEN_SVG = ROOT / "docs" / "er-diagram-chen.svg"


def encode_for_kroki(text: str) -> str:
    data = text.encode("utf-8")
    compressed = zlib.compress(data, 9)
    return base64.urlsafe_b64encode(compressed).decode("ascii")


def fetch(url: str) -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "animedb-er-renderer/1.0"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def fetch_post(url: str, body: str, content_type: str = "text/plain") -> bytes:
    req = urllib.request.Request(
        url,
        data=body.encode("utf-8"),
        method="POST",
        headers={
            "User-Agent": "animedb-er-renderer/1.0",
            "Content-Type": content_type,
        },
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read()


def render(src_path: pathlib.Path, out_png: pathlib.Path, out_svg: pathlib.Path,
           kroki_type: str) -> bool:
    if not src_path.exists():
        print(f"[ATLA] Kaynak yok: {src_path.name}")
        return True

    source = src_path.read_text(encoding="utf-8")
    encoded = encode_for_kroki(source)
    base = f"https://kroki.io/{kroki_type}"

    for fmt, out_path in (("png", out_png), ("svg", out_svg)):
        url = f"{base}/{fmt}/{encoded}"
        print(f"[*] {src_path.name} -> {fmt.upper()} render ediliyor...")
        try:
            data = fetch(url)
        except urllib.error.HTTPError as http_err:
            if http_err.code in (413, 414):
                print(f"    [*] URL cok uzun, POST ile deneniyor...")
                try:
                    post_url = f"https://kroki.io/{kroki_type}/{fmt}"
                    data = fetch_post(post_url, source)
                except Exception as exc2:
                    print(f"[HATA] POST basarisiz: {exc2}")
                    return False
            else:
                print(f"[HATA] {fmt.upper()} basarisiz: {http_err}")
                return False
        except Exception as exc:
            print(f"[HATA] {fmt.upper()} basarisiz: {exc}")
            return False
        out_path.write_bytes(data)
        print(f"    [OK] {out_path.relative_to(ROOT)} ({len(data):,} byte)")
    return True


def main() -> int:
    ok1 = render(SRC, OUT_PNG, OUT_SVG, "mermaid")
    ok2 = render(CHEN_SRC, CHEN_PNG, CHEN_SVG, "diagramsnet")
    print("\nTamamlandi.")
    return 0 if (ok1 and ok2) else 2


if __name__ == "__main__":
    sys.exit(main())
