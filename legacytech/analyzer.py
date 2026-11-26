from __future__ import annotations

import os
import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".kt", ".go", ".cs",
    ".cpp", ".c", ".h", ".hpp", ".php", ".rb", ".rs", ".sql", ".yaml",
    ".yml", ".xml", ".json", ".md", ".txt",
}

MARKER_RE = re.compile(
    r"\b(?:TODO|FIXME|HACK|XXX|TEMP|WORKAROUND|TECHNICAL\s+DEBT|D[ÍI]VIDA\s+T[ÉE]CNICA)\b",
    re.IGNORECASE,
)

CATEGORIES = (
    "testes",
    "arquitetura",
    "dependências",
    "documentação",
    "infraestrutura",
    "implementação",
)

CATEGORY_RULES = {
    "testes": ("test", "teste", "coverage", "cobertura", "flaky", "mock", "regressão", "regressao"),
    "arquitetura": ("arquitet", "boundary", "acopl", "coupling", "interface", "workaround", "módulo", "modulo"),
    "dependências": ("depend", "biblioteca", "library", "versão", "versao", "upgrade", "update"),
    "documentação": ("document", "docs", "explicar", "rationale", "comentário", "comentario"),
    "infraestrutura": ("deploy", "pipeline", "build", "config", "infra", "produção", "producao", "monitor"),
}

SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".idea"}


@dataclass
class DebtItem:
    file: str
    line: int
    evidence: str
    marker: str
    category: str
    category_confidence: str
    exposure: str
    change_count: int | None
    priority: str
    priority_score: int
    source: str = "heurística"

    def to_dict(self) -> dict:
        return asdict(self)


def iter_source_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        yield path


def classify_text(text: str) -> tuple[str, str]:
    lowered = text.casefold()
    scores = {
        category: sum(1 for keyword in keywords if keyword.casefold() in lowered)
        for category, keywords in CATEGORY_RULES.items()
    }
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "implementação", "baixa"
    tied = sum(1 for value in scores.values() if value == scores[best])
    return best, "média" if tied > 1 else "alta"


def git_change_count(root: Path, relative_file: str) -> int | None:
    try:
        # Primeiro tenta usar o repositório associado ao diretório corrente.
        # Isso também evita problemas de encoding em caminhos Windows com acentos.
        current_repo = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if current_repo.returncode == 0:
            current_dir = Path.cwd().resolve()
            relative_root = Path(os.path.relpath(str(root.resolve()), str(current_dir)))
            file_for_git = (relative_root / relative_file).as_posix()
            result = subprocess.run(
                ["git", "log", "--all", "--format=%H", "--", file_for_git],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            if result.returncode == 0 and result.stdout.strip():
                commits = {line.strip() for line in result.stdout.splitlines() if line.strip()}
                return len(commits)

        root_result = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if root_result.returncode != 0:
            return None
        git_root = Path(root_result.stdout.strip()).resolve()
        root_relative = Path(os.path.relpath(str(root.resolve()), str(git_root)))
        file_for_git = (root_relative / relative_file).as_posix()
        result = subprocess.run(
            ["git", "-C", str(git_root), "log", "--all", "--format=%H", "--", file_for_git],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    commits = {line.strip() for line in result.stdout.splitlines() if line.strip()}
    return len(commits)


def exposure_from_count(count: int | None) -> str:
    if count is None:
        return "desconhecida"
    if count >= 5:
        return "alta"
    if count >= 2:
        return "média"
    return "baixa"


def priority_for(category: str, exposure: str, evidence: str) -> tuple[str, int]:
    score = {"baixa": 1, "média": 2, "alta": 3}.get(exposure, 1)
    if category in {"testes", "arquitetura"}:
        score += 1
    if re.search(r"critical|crític|critico|urgente|seguran|pagamento|payment", evidence, re.I):
        score += 1
    score = min(score, 5)
    label = "alta" if score >= 4 else "média" if score >= 2 else "baixa"
    return label, score


def analyze(root: str | Path, ai_classifier=None) -> list[DebtItem]:
    base = Path(root).resolve()
    items: list[DebtItem] = []
    for path in iter_source_files(base):
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        relative = path.relative_to(base).as_posix()
        changes = git_change_count(base, relative)
        exposure = exposure_from_count(changes)
        for line_number, line in enumerate(lines, start=1):
            match = MARKER_RE.search(line)
            if not match:
                continue
            evidence = line.strip()[:500]
            category, confidence = classify_text(evidence)
            source = "heurística"
            if ai_classifier:
                try:
                    ai_category = ai_classifier(evidence, relative)
                    if ai_category in CATEGORIES:
                        category = ai_category
                        confidence = "IA — validar"
                        source = "IA + evidência do repositório"
                except Exception:
                    pass
            priority, score = priority_for(category, exposure, evidence)
            items.append(DebtItem(
                file=relative,
                line=line_number,
                evidence=evidence,
                marker=match.group(0),
                category=category,
                category_confidence=confidence,
                exposure=exposure,
                change_count=changes,
                priority=priority,
                priority_score=score,
                source=source,
            ))
    return sorted(items, key=lambda item: (-item.priority_score, item.file, item.line))
