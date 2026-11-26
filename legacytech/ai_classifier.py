from __future__ import annotations

import os


def build_classifier():
    """Retorna um classificador opcional baseado em OpenAI, se configurado."""
    if not os.getenv("OPENAI_API_KEY"):
        return None
    try:
        from openai import OpenAI
    except ImportError:
        return None

    client = OpenAI()
    model = os.getenv("LEGACYTECH_AI_MODEL", "gpt-4o-mini")
    allowed = {"testes", "arquitetura", "dependências", "documentação", "infraestrutura", "implementação"}

    def classify(evidence: str, file_name: str) -> str:
        prompt = (
            "Classifique este item de Dívida Técnica Autoadmitida em exatamente uma categoria: "
            "testes, arquitetura, dependências, documentação, infraestrutura ou implementação.\n"
            f"Arquivo: {file_name}\nEvidência: {evidence}\n"
            "Responda somente com o nome da categoria."
        )
        response = client.chat.completions.create(
            model=model,
            temperature=0,
            messages=[
                {"role": "system", "content": "Você classifica dívida técnica com cautela e não inventa evidências."},
                {"role": "user", "content": prompt},
            ],
        )
        answer = response.choices[0].message.content.strip().casefold()
        return next((category for category in allowed if category.casefold() == answer), "")

    return classify
