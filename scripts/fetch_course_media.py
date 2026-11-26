"""
Utilitario reutilizavel da skill personal-course-builder.
1. search-yt: Busca videos no YouTube, extrai data/duracao/views e valida via oEmbed.
2. download-yt: Baixa videos validados em MP4 (minimo 720p; opcoes 720p, 1080p ou best).
3. download-pdfs: Baixa PDFs/normas publicas validando magic bytes %PDF- e reportando datas.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

MIN_HEIGHT = 720

FORMAT_BY_QUALITY = {
    "720p": (
        "bestvideo[height=720][ext=mp4]+bestaudio[ext=m4a]/"
        "bestvideo[height=720]+bestaudio/best[height=720]/"
        "bestvideo[height>=720][height<=1080][ext=mp4]+bestaudio[ext=m4a]/"
        "bestvideo[height>=720][height<=1080]+bestaudio/best[height>=720][height<=1080]/"
        "bestvideo[height>=720]+bestaudio/best[height>=720]/bestvideo+bestaudio/best"
    ),
    "1080p": (
        "bestvideo[height=1080][ext=mp4]+bestaudio[ext=m4a]/"
        "bestvideo[height=1080]+bestaudio/best[height=1080]/"
        "bestvideo[height>=720][height<=1080][ext=mp4]+bestaudio[ext=m4a]/"
        "bestvideo[height>=720][height<=1080]+bestaudio/best[height>=720][height<=1080]/"
        "bestvideo[height>=720]+bestaudio/best[height>=720]/bestvideo+bestaudio/best"
    ),
    "best": (
        "bestvideo[height>=720][ext=mp4]+bestaudio[ext=m4a]/"
        "bestvideo[height>=720]+bestaudio/best[height>=720]/bestvideo+bestaudio/best"
    ),
}


def parse_age_years(published_text: str) -> float | None:
    if not published_text:
        return None
    s = published_text.lower()
    m = re.search(r"(\d+)\s+(ano|anos|year|years|m[eê]s|meses|month|months|semana|semanas|week|weeks|dia|dias|day|days|hora|horas|hour|hours|minuto|minutos|minute|minutes)", s)
    if not m:
        return None
    n = int(m.group(1))
    unit = m.group(2)
    if unit.startswith(("ano", "year")):
        return float(n)
    if unit.startswith(("m",)):
        return round(n / 12.0, 2)
    if unit.startswith(("semana", "week")):
        return round(n / 52.0, 2)
    if unit.startswith(("dia", "day")):
        return round(n / 365.0, 2)
    return 0.0


def extract_yt_candidates(html: str) -> list[dict]:
    candidates = []
    seen = set()
    m = re.search(r"var ytInitialData\s*=\s*(\{.*?\});</script>", html)
    if m:
        try:
            data = json.loads(m.group(1))
            stack = [data]
            while stack:
                node = stack.pop()
                if isinstance(node, dict):
                    if "videoRenderer" in node:
                        v = node["videoRenderer"]
                        vid = v.get("videoId")
                        if vid and vid not in seen:
                            seen.add(vid)
                            published = v.get("publishedTimeText", {}).get("simpleText", "")
                            candidates.append(
                                {
                                    "id": vid,
                                    "published": published,
                                    "age_years": parse_age_years(published),
                                    "duration": v.get("lengthText", {}).get("simpleText", ""),
                                    "views": v.get("viewCountText", {}).get("simpleText", ""),
                                }
                            )
                    else:
                        stack.extend(node.values())
                elif isinstance(node, list):
                    stack.extend(node)
        except Exception:
            candidates = []
            seen.clear()

    if not candidates:
        for vid in re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html):
            if vid not in seen:
                seen.add(vid)
                candidates.append({"id": vid, "published": "", "age_years": None, "duration": "", "views": ""})
    return candidates


def cmd_search_yt(query: str, max_results: int, max_age_years: float | None, this_year: bool) -> int:
    url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
    if this_year:
        url += "&sp=EgIIBQ%253D%253D"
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

    candidates = extract_yt_candidates(html)
    if max_age_years is not None:
        candidates = [
            c for c in candidates
            if c["age_years"] is None or c["age_years"] <= max_age_years
        ]

    verified = []
    for cand in candidates:
        if len(verified) >= max_results:
            break
        vid = cand["id"]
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
                        "published": cand["published"],
                        "duration": cand["duration"],
                        "views": cand["views"],
                        "url": f"https://www.youtube.com/watch?v={vid}",
                    }
                )
        except Exception:
            continue

    print(
        json.dumps(
            {
                "query": query,
                "this_year_only": this_year,
                "max_age_years": max_age_years,
                "results": verified,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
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


def probe_video_height(path: str):
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=height",
                "-of",
                "csv=p=0",
                path,
            ],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=10,
        ).strip()
        return int(out.splitlines()[0]) if out else None
    except Exception:
        return None


def resolve_quality(quality: str, max_height: int | None) -> str:
    if max_height is None:
        return quality
    if max_height <= 720:
        return "720p"
    if max_height <= 1080:
        return "1080p"
    return "best"


def cmd_download_yt(manifest_path: str, out_dir: str, quality: str) -> int:
    if not ensure_yt_dlp():
        return 1

    fmt = FORMAT_BY_QUALITY[quality]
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
            height = probe_video_height(output_path)
            entry = {"key": key, "status": "skipped", "size_mb": size_mb}
            if height:
                entry["height"] = height
                if height < MIN_HEIGHT:
                    entry["warning"] = f"Resolucao {height}p abaixo do minimo de {MIN_HEIGHT}p."
            print(f"[PULADO] {key}.mp4 ja existe ({size_mb} MB)")
            report.append(entry)
            continue

        print(f"[BAIXANDO {quality}] {key}.mp4 <- {vid} ({title})")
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
            "-o",
            output_path,
            f"https://www.youtube.com/watch?v={vid}",
        ]
        try:
            subprocess.run(cmd, check=True)
            if os.path.exists(output_path) and os.path.getsize(output_path) > 512 * 1024:
                size_mb = round(os.path.getsize(output_path) / (1024 * 1024), 2)
                height = probe_video_height(output_path)
                entry = {"key": key, "status": "ok", "size_mb": size_mb}
                if height:
                    entry["height"] = height
                    if height < MIN_HEIGHT:
                        msg = (
                            f"Resolucao obtida ({height}p) abaixo do minimo de {MIN_HEIGHT}p: "
                            "o video original nao oferece 720p+."
                        )
                        entry["warning"] = msg
                        print(f"[AVISO] {key}.mp4: {msg}")
                print(f"[OK] {key}.mp4 ({size_mb} MB{f', {height}p' if height else ''})")
                report.append(entry)
            else:
                print(f"[ERRO] {key}.mp4 incompleto ou muito pequeno.")
                report.append({"key": key, "status": "incomplete"})
        except subprocess.CalledProcessError as exc:
            print(f"[ERRO] Falha ao baixar {key} ({vid}): {exc}")
            report.append({"key": key, "status": "failed", "error": str(exc)})

    print(json.dumps({"quality_requested": quality, "videos_report": report}, ensure_ascii=False, indent=2))
    failures = [r for r in report if r["status"] not in ("ok", "skipped")]
    return 1 if failures else 0


def extract_pdf_year(data: bytes) -> int | None:
    sample = data[:65536] + data[-65536:]
    for pat in (rb"/ModDate\s*\(D:(\d{4})", rb"/CreationDate\s*\(D:(\d{4})"):
        m = re.search(pat, sample)
        if m:
            year = int(m.group(1))
            if 1990 <= year <= 2100:
                return year
    return None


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
                last_modified = resp.headers.get("Last-Modified", "")
                data = resp.read()
            if not data.startswith(b"%PDF-"):
                print(f"[REJEITADO] {filename}: conteudo retornado nao e um PDF valido (sem assinatura %PDF-).")
                report.append({"filename": filename, "status": "invalid_pdf", "url": url})
                continue
            with open(dest, "wb") as out:
                out.write(data)
            size_kb = round(len(data) / 1024, 1)
            pdf_year = extract_pdf_year(data)
            print(f"[OK] {filename} ({size_kb} KB{f', ano PDF {pdf_year}' if pdf_year else ''})")
            report.append(
                {
                    "filename": filename,
                    "status": "ok",
                    "size_kb": size_kb,
                    "pdf_year": pdf_year,
                    "last_modified": last_modified or None,
                }
            )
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
    p_search.add_argument(
        "--max-age-years",
        type=float,
        default=None,
        help="Filtrar videos publicados ha no maximo N anos (ex.: 2)",
    )
    p_search.add_argument(
        "--this-year",
        action="store_true",
        help="Aplicar filtro do YouTube para videos publicados no ultimo ano",
    )

    p_dl_yt = sub.add_parser("download-yt", help="Baixar videos validados de um JSON manifest")
    p_dl_yt.add_argument("--manifest", required=True)
    p_dl_yt.add_argument("--out-dir", required=True)
    p_dl_yt.add_argument(
        "--quality",
        choices=["720p", "1080p", "best"],
        default="720p",
        help="Qualidade desejada (minimo garantido de 720p quando disponivel)",
    )
    p_dl_yt.add_argument(
        "--max-height",
        type=int,
        default=None,
        help="Parametro legado (mapeado para 720p, 1080p ou best; nunca abaixo de 720p)",
    )

    p_dl_pdf = sub.add_parser("download-pdfs", help="Baixar e validar PDFs publicos de um JSON manifest")
    p_dl_pdf.add_argument("--manifest", required=True)
    p_dl_pdf.add_argument("--out-dir", required=True)

    args = parser.parse_args()
    if args.command == "search-yt":
        return cmd_search_yt(args.query, args.max, args.max_age_years, args.this_year)
    if args.command == "download-yt":
        quality = resolve_quality(args.quality, args.max_height)
        return cmd_download_yt(args.manifest, args.out_dir, quality)
    if args.command == "download-pdfs":
        return cmd_download_pdfs(args.manifest, args.out_dir)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
