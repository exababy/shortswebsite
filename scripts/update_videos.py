#!/usr/bin/env python3
"""Kanalın Shorts ve normal video kimliklerini videos.json dosyasına yazar.

Site bu dosyayı okuyup videoları tek tek oynatır; böylece YouTube'un
gömülü oynatma listesi yüklenemediğinde ekran siyah kalmaz.

Kullanım:  python3 scripts/update_videos.py   (yt-dlp gerekir)
"""
import json
import pathlib
import subprocess
import sys

CHANNEL_ID = "UCjeV4c2xUwVuU2nuEDJcTIQ"
OUT = pathlib.Path(__file__).resolve().parent.parent / "videos.json"


def fetch_ids(url):
    result = subprocess.run(
        ["yt-dlp", "--flat-playlist", "--print", "id", url],
        capture_output=True, text=True, timeout=900,
    )
    ids = [line.strip() for line in result.stdout.splitlines() if len(line.strip()) == 11]
    if result.returncode != 0 and not ids:
        print(result.stderr[-2000:], file=sys.stderr)
    return list(dict.fromkeys(ids))


def channel_ids(tab, prefix):
    """Kanal sekmesi tüm videoları verir; olmazsa otomatik listeyi dene
    (UUSH = yalnızca Shorts, UULF = yalnızca normal videolar)."""
    ids = fetch_ids(f"https://www.youtube.com/channel/{CHANNEL_ID}/{tab}")
    alt = fetch_ids("https://www.youtube.com/playlist?list=" + prefix + CHANNEL_ID[2:])
    return ids if len(ids) >= len(alt) else alt


def main():
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    new = {}
    for key, tab, prefix in (("shorts", "shorts", "UUSH"), ("videos", "videos", "UULF")):
        ids = channel_ids(tab, prefix)
        if not ids:
            # YouTube yanıt vermediyse eski listeyi koru; boş liste yazma
            print(f"{key}: liste alınamadı, eskisi korunuyor", file=sys.stderr)
            ids = old.get(key, [])
        elif len(ids) < len(old.get(key, [])) * 0.5:
            # Liste aniden yarıdan fazla küçüldüyse eksik gelmiştir
            print(f"{key}: {len(ids)} video geldi, eksik görünüyor; eskisi korunuyor", file=sys.stderr)
            ids = old[key]
        new[key] = ids
        print(f"{key}: {len(ids)} video")
    if not new["shorts"] and not new["videos"]:
        sys.exit("Hiç video bulunamadı; videos.json değiştirilmedi")
    OUT.write_text(json.dumps(new, indent=0, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
