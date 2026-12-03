from __future__ import annotations

import json
import subprocess
import tempfile
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

import streamlit as st

from legacytech.analyzer import analyze
from legacytech.cli import render_markdown


st.set_page_config(page_title="DebtRadar IA", page_icon="🧭", layout="wide")


def valid_github_url(value: str) -> bool:
    parsed = urlparse(value.strip())
    return parsed.scheme == "https" and parsed.netloc.lower() in {"github.com", "www.github.com"}


def clone_repository(url: str, destination: Path) -> None:
    result = subprocess.run(
        ["git", "clone", "--depth", "50", url.strip(), str(destination)],
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or "Não foi possível clonar o repositório."
        raise RuntimeError(message)


def run_analysis(url: str):
    with tempfile.TemporaryDirectory(prefix="debtradar-") as temporary_dir:
        repository_path = Path(temporary_dir) / "repository"
        clone_repository(url, repository_path)
        return analyze(repository_path)


st.title("🧭 DebtRadar IA")
st.subheader("Dívida Técnica Autoadmitida em repositórios legados")
st.write(
    "Cole o link de um repositório público do GitHub. A ferramenta identifica "
    "comentários como TODO, FIXME, HACK e WORKAROUND, classifica a dívida e "
    "estima a exposição pelo histórico de alterações."
)

with st.sidebar:
    st.header("Como funciona")
    st.markdown(
        "1. Cole uma URL pública do GitHub.\n"
        "2. Clique em **Analisar repositório**.\n"
        "3. Consulte o resumo e baixe o relatório."
    )
    st.caption("Repositórios privados exigem autenticação e não são suportados nesta PoC.")

repository_url = st.text_input(
    "Link do repositório GitHub",
    placeholder="https://github.com/usuario/projeto",
)

if st.button("🔎 Analisar repositório", type="primary", disabled=not repository_url.strip()):
    if not valid_github_url(repository_url):
        st.error("Informe uma URL HTTPS válida do GitHub, por exemplo: https://github.com/usuario/projeto")
    else:
        try:
            with st.spinner("Clonando e analisando o repositório..."):
                items = run_analysis(repository_url)
            st.session_state["items"] = items
            st.session_state["repository_url"] = repository_url
            st.success(f"Análise concluída: {len(items)} item(ns) encontrado(s).")
        except Exception as error:
            st.error(f"Não foi possível concluir a análise: {error}")

items = st.session_state.get("items")
if items is not None:
    categories = Counter(item.category for item in items)
    priorities = Counter(item.priority for item in items)

    st.divider()
    st.caption(f"Repositório analisado: {st.session_state.get('repository_url', '')}")
    metric_columns = st.columns(4)
    metric_columns[0].metric("Itens encontrados", len(items))
    metric_columns[1].metric("Prioridade alta", priorities.get("alta", 0))
    metric_columns[2].metric("Prioridade média", priorities.get("média", 0))
    metric_columns[3].metric("Categorias", len(categories))

    st.subheader("Distribuição por categoria")
    if categories:
        st.bar_chart(dict(categories))
    else:
        st.info("Nenhum marcador de Dívida Técnica Autoadmitida foi encontrado.")

    if items:
        st.subheader("Itens identificados")
        rows = [
            {
                "Arquivo": item.file,
                "Linha": item.line,
                "Categoria": item.category,
                "Exposição": item.exposure,
                "Prioridade": item.priority,
                "Evidência": item.evidence,
            }
            for item in items
        ]
        st.dataframe(rows, use_container_width=True, hide_index=True)

    markdown_report = render_markdown(items)
    json_report = json.dumps([item.to_dict() for item in items], ensure_ascii=False, indent=2)
    st.subheader("Baixar resultados")
    download_columns = st.columns(2)
    download_columns[0].download_button(
        "⬇️ Baixar relatório Markdown",
        data=markdown_report,
        file_name="debtradar-relatorio.md",
        mime="text/markdown",
    )
    download_columns[1].download_button(
        "⬇️ Baixar relatório JSON",
        data=json_report,
        file_name="debtradar-relatorio.json",
        mime="application/json",
    )
