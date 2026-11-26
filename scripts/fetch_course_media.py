"""
Utilitario reutilizavel da skill personal-course-builder.
1. search-yt: Busca videos no YouTube e valida via oEmbed (zero IDs inventados).
2. download-yt: Baixa videos validados em MP4 <=720p via yt-dlp + ffmpeg.
3. download-pdfs: Baixa PDFs/normas publicas validando magic bytes %PDF-.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


def cmd_search_yt(query: str, max_results: int) -> int:
    url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception as exc:
        print(json.dumps({"error": f"Falha ao buscar no YouTube: {exc}"}, ensure_ascii=False))
        return 1

    raw_ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
    unique_ids = []
    for vid in raw_ids:
        if vid not in unique_ids:
            unique_ids.append(vid)

    verified = []
    for vid in unique_ids:
        if len(verified) >= max_results:
            break
        oembed_url = (
            f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
        )
        try:
            oreq = urllib.request.Request(oembed_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(oreq, timeout=8) as oresp:
                odata = json.loads(oresp.read().decode("utf-8"))
                verified.append(
                    {
                        "id": vid,
                        "title": odata.get("title", ""),
                        "author": odata.get("author_name", ""),
                        "url": f"https://www.youtube.com/watch?v={vid}",
                    }
                )
        except Exception:
            continue

    print(json.dumps({"query": query, "results": verified}, ensure_ascii=False, indent=2))
    return 0


def ensure_yt_dlp() -> bool:
    try:
        subprocess.run(
            [sys.executable, "-m", "yt_dlp", "--version"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except Exception:
        print("[*] yt-dlp nao encontrado. Instalando via pip...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "yt-dlp"], check=True)
            return True
        except Exception as exc:
            print(f"[ERRO] Nao foi possivel instalar yt-dlp: {exc}")
            return False


def cmd_download_yt(manifest_path: str, out_dir: str, max_height: int) -> int:
    if not ensure_yt_dlp():
        return 1

    os.makedirs(out_dir, exist_ok=True)
    with open(manifest_path, "r", encoding="utf-8") as f:
        items = json.load(f)

    report = []
    for item in items:
        key = item["key"]
        vid = item["id"]
        title = item.get("title", key)
        output_path = os.path.join(out_dir, f"{key}.mp4")

        if os.path.exists(output_path) and os.path.getsize(output_path) > 512 * 1024:
            size_mb = round(os.path.getsize(output_path) / (1024 * 1024), 2)
            print(f"[PULADO] {key}.mp4 ja existe ({size_mb} MB)")
            report.append({"key": key, "status": "skipped", "size_mb": size_mb})
            continue

        print(f"[BAIXANDO] {key}.mp4 <- {vid} ({title})")
        fmt = (
            f"bestvideo[height<={max_height}][ext=mp4]+bestaudio[ext=m4a]/"
            f"best[height<={max_height}][ext=mp4]/best[height<={max_height}]/best"
        )
        cmd = [
            sys.executable,
            "-m",
            "yt_dlp",
            "-f",
            fmt,
            "--merge-output-format",
            "mp4",
            "--extractor-args",
            "youtube:player_client=android,web",
            "--no-playlist",
            "--no-check-certificates",
            "-o",
            output_path,
            f"https://www.youtube.com/watch?v={vid}",
        ]
        try:
            subprocess.run(cmd, check=True)
            if os.path.exists(output_path) and os.path.getsize(output_path) > 512 * 1024:
                size_mb = round(os.path.getsize(output_path) / (1024 * 1024), 2)
                print(f"[OK] {key}.mp4 ({size_mb} MB)")
                report.append({"key": key, "status": "ok", "size_mb": size_mb})
            else:
                print(f"[ERRO] {key}.mp4 incompleto ou muito pequeno.")
                report.append({"key": key, "status": "incomplete"})
        except subprocess.CalledProcessError as exc:
            print(f"[ERRO] Falha ao baixar {key} ({vid}): {exc}")
            report.append({"key": key, "status": "failed", "error": str(exc)})

    print(json.dumps({"videos_report": report}, ensure_ascii=False, indent=2))
    failures = [r for r in report if r["status"] not in ("ok", "skipped")]
    return 1 if failures else 0


def cmd_download_pdfs(manifest_path: str, out_dir: str) -> int:
    os.makedirs(out_dir, exist_ok=True)
    with open(manifest_path, "r", encoding="utf-8") as f:
        items = json.load(f)

    report = []
    for item in items:
        filename = item["filename"]
        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"
        url = item["url"]
        dest = os.path.join(out_dir, filename)

        print(f"[BAIXANDO PDF] {filename} <- {url}")
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
            if not data.startswith(b"%PDF-"):
                print(f"[REJEITADO] {filename}: conteudo retornado nao e um PDF valido (sem assinatura %PDF-).")
                report.append({"filename": filename, "status": "invalid_pdf", "url": url})
                continue
            with open(dest, "wb") as out:
                out.write(data)
            size_kb = round(len(data) / 1024, 1)
            print(f"[OK] {filename} ({size_kb} KB)")
            report.append({"filename": filename, "status": "ok", "size_kb": size_kb})
        except Exception as exc:
            print(f"[ERRO] Falha ao baixar {filename}: {exc}")
            report.append({"filename": filename, "status": "failed", "error": str(exc)})

    print(json.dumps({"pdfs_report": report}, ensure_ascii=False, indent=2))
    failures = [r for r in report if r["status"] != "ok"]
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Media & Norms fetcher for personal-course-builder")
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search-yt", help="Buscar e validar videos no YouTube")
    p_search.add_argument("--query", required=True)
    p_search.add_argument("--max", type=int, default=6)

    p_dl_yt = sub.add_parser("download-yt", help="Baixar videos validados de um JSON manifest")
    p_dl_yt.add_argument("--manifest", required=True)
    p_dl_yt.add_argument("--out-dir", required=True)
    p_dl_yt.add_argument("--max-height", type=int, default=720)

    p_dl_pdf = sub.add_parser("download-pdfs", help="Baixar e validar PDFs publicos de um JSON manifest")
    p_dl_pdf.add_argument("--manifest", required=True)
    p_dl_pdf.add_argument("--out-dir", required=True)

    args = parser.parse_args()
    if args.command == "search-yt":
        return cmd_search_yt(args.query, args.max)
    if args.command == "download-yt":
        return cmd_download_yt(args.manifest, args.out_dir, args.max_height)
    if args.command == "download-pdfs":
        return cmd_download_pdfs(args.manifest, args.out_dir)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
