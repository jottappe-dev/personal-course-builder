"""
Monta e valida uma pasta de curso a partir do template em assets/template/
e de um arquivo JSON de definicao do curso (course.json).

Uso:
  python scripts/build_course.py --data course.json --out-dir "C:/.../meu_curso"
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
TEMPLATE_DIR = os.path.join(SKILL_DIR, "assets", "template")

DOMAIN_ACCENTS = {
    "tech": "#2563eb",
    "tecnologia": "#2563eb",
    "ia": "#2563eb",
    "programacao": "#2563eb",
    "seguranca": "#2563eb",
    "engenharia": "#0f766e",
    "arquitetura": "#0f766e",
    "exatas": "#0f766e",
    "direito": "#881337",
    "humanas": "#881337",
    "financas": "#b45309",
    "negocios": "#b45309",
    "idiomas": "#4f46e5",
    "saude": "#047857",
    "biologicas": "#047857",
    "design": "#be185d",
    "musica": "#be185d",
    "arte": "#be185d",
}


def detect_python_command() -> str:
    for candidate in ("python", "py"):
        if not shutil.which(candidate):
            continue
        try:
            subprocess.run(
                [candidate, "--version"],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
            return candidate
        except Exception:
            continue
    exe = sys.executable
    return f'& "{exe}"' if " " in exe else exe


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return s or "curso"


def normalize_course_data(data: dict, out_dir: str) -> dict:
    out_abs = os.path.abspath(out_dir)
    course = dict(data)
    course.setdefault("id", slugify(course.get("title", os.path.basename(out_abs))))
    domain = str(course.get("domain", "tech")).lower().strip()
    if not course.get("accent"):
        course["accent"] = DOMAIN_ACCENTS.get(domain, "#2563eb")
    course["courseRoot"] = out_abs
    course["pythonCmd"] = detect_python_command()
    course.setdefault("videoMode", "local")

    for mod in course.get("modules", []):
        lab = mod.get("lab")
        if isinstance(lab, dict) and not lab.get("script") and lab.get("command"):
            m = re.match(r'^(?:python3?|py)\s+"?([^"]+)"?(.*)$', lab["command"].strip())
            if m:
                lab["script"] = m.group(1).strip()
                extra_args = m.group(2).strip()
                if extra_args and not lab.get("args"):
                    lab["args"] = extra_args
    return course


def copy_template(out_dir: str, title: str) -> None:
    if not os.path.isdir(TEMPLATE_DIR):
        raise FileNotFoundError(f"Template nao encontrado em {TEMPLATE_DIR}")
    os.makedirs(out_dir, exist_ok=True)
    for name in ("index.html", "server.py", "iniciar_plataforma.bat"):
        src = os.path.join(TEMPLATE_DIR, name)
        dst = os.path.join(out_dir, name)
        shutil.copy2(src, dst)

    # Atualiza <title> inicial do index.html para evitar flash antes do JS
    index_path = os.path.join(out_dir, "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        html = f.read()
    safe_title = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    html = html.replace("<title>Plataforma de estudos</title>", f"<title>{safe_title}</title>", 1)
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html)


def write_course_data_js(course: dict, out_dir: str) -> str:
    js_path = os.path.join(out_dir, "course-data.js")
    payload = json.dumps(course, ensure_ascii=False, indent=2)
    with open(js_path, "w", encoding="utf-8") as f:
        f.write("window.COURSE = ")
        f.write(payload)
        f.write(";\n")
    return js_path


def verify_course(course: dict, out_dir: str) -> dict:
    issues = []
    warnings = []

    server_py = os.path.join(out_dir, "server.py")
    try:
        subprocess.run([sys.executable, "-m", "py_compile", server_py], check=True)
    except subprocess.CalledProcessError as exc:
        issues.append(f"Erro de sintaxe em server.py: {exc}")

    video_mode = course.get("videoMode", "local")
    videos_ok = 0
    pdfs_ok = 0
    labs_ok = 0

    for mod in course.get("modules", []):
        lab = mod.get("lab")
        if isinstance(lab, dict) and lab.get("script"):
            lab_path = os.path.join(out_dir, lab["script"])
            if os.path.isfile(lab_path):
                labs_ok += 1
                if lab_path.lower().endswith(".py"):
                    try:
                        subprocess.run([sys.executable, "-m", "py_compile", lab_path], check=True)
                    except subprocess.CalledProcessError as exc:
                        issues.append(f"Erro de sintaxe no lab {lab['script']}: {exc}")
            else:
                issues.append(f"Script de lab ausente: {lab['script']}")

        for pdf in mod.get("pdfs", []):
            pdfs_ok += _check_pdf(out_dir, pdf, issues)

        for lesson in mod.get("lessons", []):
            key = lesson.get("key", "")
            if video_mode == "local":
                vpath = os.path.join(out_dir, "videos", f"{key}.mp4")
                if not os.path.isfile(vpath):
                    warnings.append(f"Video local ausente (usara YouTube): videos/{key}.mp4")
                elif os.path.getsize(vpath) < 100 * 1024:
                    warnings.append(f"Video local suspeito (<100 KB): videos/{key}.mp4")
                else:
                    videos_ok += 1
            for pdf in lesson.get("pdfs", []):
                pdfs_ok += _check_pdf(out_dir, pdf, issues)

    return {
        "ok": len(issues) == 0,
        "out_dir": os.path.abspath(out_dir),
        "videos_ok": videos_ok,
        "pdfs_ok": pdfs_ok,
        "labs_ok": labs_ok,
        "warnings": warnings,
        "issues": issues,
    }


def _check_pdf(out_dir: str, pdf: dict, issues: list) -> int:
    fname = pdf.get("file", "")
    path = os.path.join(out_dir, "docs_normas", fname)
    if not os.path.isfile(path):
        issues.append(f"PDF ausente: docs_normas/{fname}")
        return 0
    with open(path, "rb") as f:
        if not f.read(5).startswith(b"%PDF-"):
            issues.append(f"Arquivo nao e PDF valido (%PDF-): docs_normas/{fname}")
            return 0
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Monta a plataforma HTML a partir de course.json")
    parser.add_argument("--data", required=True, help="Caminho para o arquivo JSON do curso")
    parser.add_argument("--out-dir", required=True, help="Pasta de destino do curso")
    args = parser.parse_args()

    with open(args.data, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    course = normalize_course_data(raw_data, args.out_dir)
    copy_template(args.out_dir, course.get("title", "Plataforma de estudos"))
    write_course_data_js(course, args.out_dir)
    report = verify_course(course, args.out_dir)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
