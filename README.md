# DebtRadar IA

O DebtRadar IA é uma proposta de ferramenta para apoiar a identificação, classificação e priorização de **Dívida Técnica Autoadmitida** (Self-Admitted Technical Debt, ou SATD) em sistemas legados. A equipe pode usar as evidências encontradas para investigar limitações registradas por desenvolvedores e decidir quais itens merecem atenção.

Este projeto é uma prova de conceito desenvolvida para a disciplina de Dívida Técnica e Evolução de Software da PUC Minas. A interface atual usa regras heurísticas; a análise contextual e a priorização por inteligência artificial são evoluções planejadas.

## O que a versão atual faz

1. Recebe o endereço de um repositório público do GitHub e cria uma cópia temporária.
2. Procura marcadores como `TODO`, `FIXME`, `HACK`, `WORKAROUND` e `TECHNICAL DEBT` em arquivos reconhecidos.
3. Sugere uma categoria por palavras-chave: testes, arquitetura, dependências, documentação, infraestrutura ou implementação.
4. Consulta o histórico Git disponível para estimar a exposição do arquivo e calcula uma prioridade heurística.
5. Apresenta um resumo, uma tabela com as evidências e relatórios para download em Markdown ou JSON.

A ferramenta identifica **possíveis** dívidas. A equipe deve conferir a evidência e o contexto antes de tomar uma decisão.

## Requisitos

- Python 3
- Git instalado e disponível no terminal
- Acesso à internet para clonar repositórios públicos

## Como executar no Windows

No PowerShell, na pasta do projeto, crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale a interface e inicie a aplicação:

```powershell
python -m pip install -r requirements-ui.txt
python -m streamlit run app.py
```

No navegador, informe a URL de um repositório público, clique em **Analisar repositório** e consulte os resultados. Para interromper o servidor, pressione `Ctrl+C` no terminal.

## Como interpretar os resultados

- **Arquivo e linha:** localização da ocorrência no repositório.
- **Evidência:** trecho da linha que contém o marcador.
- **Categoria:** sugestão baseada em palavras-chave. Sem uma correspondência específica, a categoria padrão é implementação.
- **Exposição:** número de commits encontrados para o arquivo no histórico disponível: baixa para 0 ou 1, média para 2 a 4 e alta para 5 ou mais. Se a consulta falhar, aparece como desconhecida.
- **Prioridade:** pontuação inicial de 1, 2 ou 3 conforme a exposição; a exposição desconhecida recebe 1 ponto. Soma-se 1 ponto para as categorias testes ou arquitetura e 1 ponto caso a evidência contenha termos como `payment`, `pagamento` ou `urgente`. O resultado é baixo com 1 ponto, médio com 2 ou 3, e alto com 4 ou 5.

Essas regras são aproximações de triagem: não medem diretamente o impacto no negócio, os juros ou o custo de tratamento.

## Limitações

- A busca encontra linhas com marcadores, inclusive em documentação e outros textos; nem toda ocorrência é dívida técnica.
- Dívidas que não usam os marcadores reconhecidos podem não ser encontradas.
- A interface limita o clone aos 50 commits mais recentes; assim, a exposição não representa todo o histórico do projeto.
- A exposição contabiliza mudanças no arquivo, não necessariamente mudanças no item de dívida.
- A prioridade e a classificação precisam de revisão humana e podem conter falsos positivos ou classificações inadequadas.
- A interface analisa repositórios públicos. O uso de repositórios privados não está implementado.

## Evolução planejada com IA

A proposta é utilizar IA para interpretar o comentário e o contexto de código, explicar a classificação e sugerir prioridades com base em evidências disponíveis. Futuramente, a análise poderá incluir issues, criticidade informada pela equipe e estimativas de tratamento. A ferramenta deverá indicar informações ausentes e permitir que a equipe valide a recomendação.

Essas funcionalidades contextuais e a **priorização por IA ainda não estão implementadas** na interface. O projeto mantém uma integração opcional de classificação por IA na linha de comando, separada da interface, que requer configuração e não é usada na demonstração padrão.

## Inspirações

SATDBailiff, DebtViz e TagDebt inspiram a identificação de dívida autoadmitida; VisminerTD inspira a análise da evolução do repositório; e AnaConDebt inspira a discussão sobre exposição e priorização. A proposta combina essas ideias em um fluxo de triagem com evidências para revisão humana.
