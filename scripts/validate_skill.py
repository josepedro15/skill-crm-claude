#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "configurar-organizacao-crpro"
SKILL = SKILL_DIR / "SKILL.md"
CATALOG = SKILL_DIR / "reference" / "catalogo-tools.md"
TEXT_EXTENSIONS = {".md", ".py", ".yml", ".yaml", ".json", ".toml"}


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def validate_frontmatter() -> None:
    content = SKILL.read_text(encoding="utf-8")
    if not content.startswith("---\n"):
        fail("SKILL.md não começa com frontmatter no byte 0")
    _, separator, remainder = content.partition("---\n")
    raw, closing, body = remainder.partition("\n---\n")
    if not separator or not closing:
        fail("frontmatter não foi fechado")
    data = yaml.safe_load(raw)
    if not isinstance(data, dict):
        fail("frontmatter não é um mapping YAML")
    for key in ("name", "description", "version", "author", "license"):
        if not data.get(key):
            fail(f"frontmatter sem {key}")
    hermes_meta = data.get("metadata", {}).get("hermes", {})
    if not isinstance(hermes_meta.get("tags"), list) or not hermes_meta["tags"]:
        fail("frontmatter sem metadata.hermes.tags")
    if data["name"] != SKILL_DIR.name:
        fail("name do frontmatter diverge do diretório")
    if len(str(data["name"])) > 64:
        fail("name excede 64 caracteres")
    if len(str(data["description"])) > 1024:
        fail("description excede 1024 caracteres")
    if not body.strip():
        fail("SKILL.md sem corpo")
    if len(content) > 100_000:
        fail("SKILL.md excede 100.000 caracteres")


def validate_relative_links() -> None:
    link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    code_ref_re = re.compile(r"`((?:reference|references|scripts|templates|assets)/[^`]+)`")
    missing: list[str] = []
    for md in SKILL_DIR.rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        refs = list(link_re.findall(text)) + list(code_ref_re.findall(text))
        for ref in refs:
            ref = ref.split("#", 1)[0].strip()
            if (
                not ref
                or "://" in ref
                or ref.startswith("#")
                or not (ref.startswith(("./", "../", "reference/", "references/", "scripts/", "templates/", "assets/")) or ref.endswith(".md"))
            ):
                continue
            target = (md.parent / ref).resolve()
            if not target.exists():
                missing.append(f"{md.relative_to(ROOT)} -> {ref}")
    if missing:
        fail("referências ausentes:\n  " + "\n  ".join(missing))


def validate_tool_catalog() -> None:
    text = CATALOG.read_text(encoding="utf-8")
    tools = re.findall(r"^### `([a-z][a-z0-9_]*)`", text, flags=re.MULTILINE)
    unique = sorted(set(tools))
    if len(unique) != 25:
        fail(f"catálogo deveria ter 25 tools, encontrou {len(unique)}: {unique}")
    if "list_organizations" not in unique or "agent_delete_tool" not in unique:
        fail("catálogo sem tools sentinela")


def validate_evals() -> None:
    path = ROOT / "evals" / "skill-cases.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    required = {"positive_activation": 3, "negative_activation": 3, "behavioral": 4}
    for section, minimum in required.items():
        cases = data.get(section, []) if isinstance(data, dict) else []
        if not isinstance(cases, list) or len(cases) < minimum:
            fail(f"evals insuficientes em {section}: esperado >= {minimum}")
        for case in cases:
            if not isinstance(case, dict) or not case.get("prompt") or not case.get("expects"):
                fail(f"caso de eval inválido em {section}")


def validate_secret_scan() -> None:
    patterns = {
        "token MCP": re.compile(r"mcp_[A-Za-z0-9]{30,}"),
        "bearer literal": re.compile(r"Authorization\s*:\s*Bearer\s+(?!\$\{|<|SEU_|\*\*\*)\S+", re.I),
        "GitHub PAT": re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
    }
    findings: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in patterns.items():
            if pattern.search(text):
                findings.append(f"{label}: {path.relative_to(ROOT)}")
    if findings:
        fail("possíveis segredos:\n  " + "\n  ".join(findings))


def main() -> None:
    validate_frontmatter()
    validate_relative_links()
    validate_tool_catalog()
    validate_evals()
    validate_secret_scan()
    print("OK: frontmatter, referências, 25 tools, evals e secret scan")


if __name__ == "__main__":
    main()
