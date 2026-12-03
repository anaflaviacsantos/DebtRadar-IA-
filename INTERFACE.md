# Interface web

Instale a dependência da interface dentro do ambiente virtual:

```powershell
pip install -r requirements-ui.txt
```

Inicie a aplicação:

```powershell
streamlit run app.py
```

Cole a URL de um repositório público do GitHub, clique em **Analisar repositório** e consulte as métricas, a distribuição das categorias e a tabela de itens. A interface permite baixar os relatórios em Markdown e JSON.

Para ativar a classificação generativa, marque **Usar classificação por IA** e configure `OPENAI_API_KEY` antes de iniciar o Streamlit.
