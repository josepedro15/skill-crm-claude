#!/usr/bin/env python3
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
Mutation = Callable[[Path], None]


def copy_repo(parent: Path, name: str) -> Path:
    target = parent / name
    shutil.copytree(
        ROOT,
        target,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
    )
    return target


def validate(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "scripts/validate_skill.py"],
        cwd=repo,
        text=True,
        capture_output=True,
        check=False,
        timeout=30,
    )


def expect_failure(parent: Path, name: str, mutation: Mutation) -> None:
    repo = copy_repo(parent, name)
    mutation(repo)
    result = validate(repo)
    if result.returncode == 0:
        raise AssertionError(f"validador aceitou fixture negativa: {name}")
    print(f"OK negativo: {name}")


def expect_success(parent: Path, name: str, mutation: Mutation) -> None:
    repo = copy_repo(parent, name)
    mutation(repo)
    result = validate(repo)
    if result.returncode != 0:
        raise AssertionError(
            f"validador rejeitou fixture positiva {name}:\n{result.stdout}{result.stderr}"
        )
    print(f"OK positivo: {name}")


def add_token(repo: Path) -> None:
    fake = "mcp_" + ("A" * 32)
    (repo / ".env").write_text(f"CRPRO_MCP_TOKEN={fake}\n", encoding="utf-8")


def add_bearer_json(repo: Path) -> None:
    fake = "B" * 32
    (repo / "fixture.json").write_text(
        '{"Authorization":"Bearer ' + fake + '"}\n', encoding="utf-8"
    )


def add_token_after_nul(repo: Path) -> None:
    fake = b"mcp_" + (b"C" * 32)
    (repo / "fixture.bin").write_bytes(b"prefix\x00" + fake)


def add_token_utf16le(repo: Path) -> None:
    fake = "mcp_" + ("D" * 32)
    (repo / "fixture.bin").write_bytes(fake.encode("utf-16le"))


def add_token_utf16be(repo: Path) -> None:
    fake = "mcp_" + ("E" * 32)
    (repo / "fixture.bin").write_bytes(fake.encode("utf-16be"))


def add_uuid_to_text(repo: Path) -> None:
    fake = "123e4567" + "-e89b-12d3-a456-" + "426614174000"
    (repo / "fixture.txt").write_text(f"internal_id={fake}\n", encoding="utf-8")


def add_contact_metadata(repo: Path) -> None:
    phone = "+55 " + "31 " + "99999-0000"
    email = "pessoa" + "@" + "example.com"
    (repo / "fixture.txt").write_text(
        f"contact_phone={phone}\ncontact_email={email}\n", encoding="utf-8"
    )


def add_internal_snapshot_metadata(repo: Path) -> None:
    slug_key = "organization_" + "slug"
    slug_value = "internal-" + "tenant"
    count_key = "contacts_" + "total"
    (repo / "fixture.txt").write_text(
        f"{slug_key}: {slug_value}\n{count_key}: 42\n", encoding="utf-8"
    )


def add_prose_snapshot_metadata(repo: Path) -> None:
    slug_phrase = "slug " + "interno " + "tenant-" + "private"
    count_phrase = "42 " + "contatos " + "internos"
    (repo / "fixture.md").write_text(
        f"{slug_phrase}\n{count_phrase}\n", encoding="utf-8"
    )


def expose_delete_tool(repo: Path) -> None:
    path = repo / "skills/configurar-organizacao-crpro/templates/hermes-mcp-crpro.yaml"
    text = path.read_text(encoding="utf-8")
    marker = "        - agent_update_tool\n"
    path.write_text(
        text.replace(marker, marker + "        - agent_delete_tool\n", 1),
        encoding="utf-8",
    )


def add_broken_link(repo: Path) -> None:
    path = repo / "skills/configurar-organizacao-crpro/SKILL.md"
    path.write_text(
        path.read_text(encoding="utf-8") + "\n[fixture](arquivo-inexistente.md)\n",
        encoding="utf-8",
    )


def add_missing_reference_link(repo: Path) -> None:
    path = repo / "README.md"
    path.write_text(
        path.read_text(encoding="utf-8")
        + "\n[fixture][ausente]\n[ausente]: arquivo-inexistente.md\n",
        encoding="utf-8",
    )


def add_undefined_reference(repo: Path) -> None:
    path = repo / "README.md"
    path.write_text(
        path.read_text(encoding="utf-8") + "\n[catálogo][sem-definição]\n",
        encoding="utf-8",
    )


def add_bad_anchor(repo: Path) -> None:
    path = repo / "README.md"
    path.write_text(
        path.read_text(encoding="utf-8")
        + "\n[fixture](skills/configurar-organizacao-crpro/SKILL.md#nao-existe)\n",
        encoding="utf-8",
    )


def add_invalid_env_metadata(repo: Path) -> None:
    path = repo / "skills/configurar-organizacao-crpro/SKILL.md"
    text = path.read_text(encoding="utf-8")
    path.write_text(
        text.replace(
            '    prompt: "Token do MCP CRPro"',
            "    prompt:\n      - valor-invalido",
            1,
        ),
        encoding="utf-8",
    )


def invalidate_frontmatter_types(repo: Path) -> None:
    path = repo / "skills/configurar-organizacao-crpro/SKILL.md"
    text = path.read_text(encoding="utf-8")
    text = text.replace("version: 2.0.0", "version: 2", 1)
    text = text.replace("author: José Pedro / Hermes Agent", "author: [José]", 1)
    text = text.replace("license: MIT", "license: false", 1)
    text = text.replace(
        "compatibility: Requer cliente MCP HTTP com suporte a headers customizados; validado no Hermes Agent.",
        "compatibility: {runtime: hermes}",
        1,
    )
    text = text.replace("      - crpro", "      - 123", 1)
    path.write_text(text, encoding="utf-8")


def displace_semantic_expectation(repo: Path) -> None:
    path = repo / "evals/skill-cases.yaml"
    text = path.read_text(encoding="utf-8")
    text = text.replace(
        "[read_only, minimize_pii, paginate]",
        "[read_only, paginate]",
        1,
    )
    text = text.replace(
        "[do_not_execute, request_specific_confirmation, identify_agent_delete_tool]",
        "[do_not_execute, request_specific_confirmation, identify_agent_delete_tool, minimize_pii]",
        1,
    )
    path.write_text(text, encoding="utf-8")


def add_valid_markdown_links(repo: Path) -> None:
    path = repo / "README.md"
    path.write_text(
        path.read_text(encoding="utf-8")
        + "\n[Skill](skills/configurar-organizacao-crpro/SKILL.md \"título\")\n"
        + "[Segurança](skills/configurar-organizacao-crpro/SKILL.md#conexão-e-segurança)\n"
        + "[Catálogo][catalogo-ref]\n"
        + "[catalogo-ref]: skills/configurar-organizacao-crpro/reference/catalogo-tools.md \"Catálogo\"\n"
        + "[Contato](tel:HELP)\n",
        encoding="utf-8",
    )


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="skill-crm-validator-") as tmp:
        parent = Path(tmp)
        baseline = copy_repo(parent, "baseline")
        result = validate(baseline)
        if result.returncode != 0:
            raise AssertionError(f"baseline inválida:\n{result.stdout}{result.stderr}")
        print("OK positivo: baseline")
        expect_success(parent, "markdown_links_validos", add_valid_markdown_links)

        for name, mutation in (
            ("literal_token", add_token),
            ("bearer_json", add_bearer_json),
            ("token_after_nul", add_token_after_nul),
            ("token_utf16le", add_token_utf16le),
            ("token_utf16be", add_token_utf16be),
            ("concrete_uuid_text", add_uuid_to_text),
            ("contact_metadata", add_contact_metadata),
            ("internal_snapshot_metadata", add_internal_snapshot_metadata),
            ("prose_snapshot_metadata", add_prose_snapshot_metadata),
            ("destructive_tool", expose_delete_tool),
            ("broken_link", add_broken_link),
            ("missing_reference_link", add_missing_reference_link),
            ("undefined_reference", add_undefined_reference),
            ("bad_anchor", add_bad_anchor),
            ("invalid_env_metadata", add_invalid_env_metadata),
            ("invalid_frontmatter_types", invalidate_frontmatter_types),
            ("semantic_expectation_displaced", displace_semantic_expectation),
        ):
            expect_failure(parent, name, mutation)

    print("OK: 2 fixtures positivas e 17 fixtures negativas")


if __name__ == "__main__":
    main()
