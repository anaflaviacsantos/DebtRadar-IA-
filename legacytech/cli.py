from __future__ import annotations

import argparse
import json
from pathlib import Path

from .ai_classifier import build_classifier
from .analyzer import analyze


def render_markdown(items) -> str:
    lines = [
        "# Relatório DebtRadar IA",
        "",
        "Identificação de Dívida Técnica Autoadmitida com classificação e exposição.",
        "",
        f"**Itens encontrados:** {len(items)}",
        "",
    ]
    if not items:
        lines.append("Nenhum marcador de dívida técnica foi encontrado.")
        return "\n".join(lines) + "\n"
    for index, item in enumerate(items, start=1):
        lines.extend([
            f"## {index}. {item.file}:{item.line}",
            "",
            f"- **Categoria:** {item.category} ({item.category_confidence})",
            f"- **Prioridade heurística:** {item.priority} ({item.priority_score}/5)",
            f"- **Exposição:** {item.exposure} ({item.change_count if item.change_count is not None else 'sem histórico'} alterações)",
            f"- **Marcador:** `{item.marker}`",
            f"- **Evidência:** `{item.evidence}`",
            f"- **Fonte da classificação:** {item.source}",
            "",
            "> A classificação é uma hipótese para apoiar triagem e deve ser validada pela equipe.",
            "",
        ])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Identifica e classifica SATD em um repositório.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    analyze_parser = subparsers.add_parser("analyze", help="analisa um diretório")
    analyze_parser.add_argument("path", help="diretório do repositório")
    analyze_parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    analyze_parser.add_argument("--output", help="arquivo de saída; imprime no terminal se omitido")
    analyze_parser.add_argument("--ai", action="store_true", help="usa classificação opcional por IA")
    args = parser.parse_args()

    classifier = build_classifier() if args.ai else None
    items = analyze(args.path, ai_classifier=classifier)
    if args.format == "json":
        rendered = json.dumps([item.to_dict() for item in items], ensure_ascii=False, indent=2)
    else:
        rendered = render_markdown(items)
    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8")
        print(f"Relatório salvo em: {output.resolve()}")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
