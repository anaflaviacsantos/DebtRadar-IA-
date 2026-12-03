# LegacyTech DebtRadar

Prova de conceito para a disciplina de Dívida Técnica e Evolução de Software.

O DebtRadar identifica **Dívida Técnica Autoadmitida (SATD)** em comentários de um repositório, classifica cada ocorrência e cruza o resultado com a frequência de alteração do arquivo. A saída é um relatório de itens de dívida com evidências, categoria, exposição e prioridade heurística.

## O que a PoC faz

1. Procura marcadores como `TODO`, `FIXME`, `HACK`, `WORKAROUND`, `DÍVIDA` e `TECHNICAL DEBT`.
2. Classifica a ocorrência em uma categoria: implementação, testes, arquitetura, documentação, dependências ou infraestrutura.
3. Consulta o histórico Git para estimar a exposição do arquivo.
4. Gera um relatório JSON ou Markdown.
5. Opcionalmente envia cada ocorrência para um modelo de IA, usando as mesmas categorias e mantendo a evidência original.

## Executar sem dependências externas

Na pasta do projeto:

```powershell
python -m legacytech.cli analyze demo_repo --format markdown --output reports/demo.md
```

Também é possível analisar outro diretório:

```powershell
python -m legacytech.cli analyze C:\caminho\para\repositorio --format json --output reports/resultado.json
```

O analisador funciona mesmo que o diretório não tenha histórico Git. Nesse caso, a exposição será marcada como `desconhecida`.

## Usar classificação por IA

Instale a dependência opcional:

```powershell
pip install -r requirements-ai.txt
```

Configure a chave na sessão atual do PowerShell e execute:

```powershell
$env:OPENAI_API_KEY = "sua-chave"
python -m legacytech.cli analyze demo_repo --ai --format markdown --output reports/demo-ai.md
```

O modelo não recebe o repositório inteiro: recebe apenas o comentário identificado e o contexto mínimo do arquivo. A recomendação deve ser validada por uma pessoa.

## Usar a interface web

Instale o requisito da interface:

```powershell
pip install -r requirements-ui.txt
```

Inicie a aplicação:

```powershell
streamlit run app.py
```

O navegador abrirá uma tela para colar a URL de um repositório público do GitHub. Depois da análise, a interface mostra métricas, distribuição por categoria, tabela de itens e botões para baixar os relatórios em Markdown e JSON.

## Escopo e limitações

Esta PoC identifica dívida autoadmitida; ela não afirma detectar toda a dívida técnica existente. A classificação automática é uma hipótese baseada em palavras-chave e, opcionalmente, em IA. A exposição baseada no Git é um indicador de frequência, não uma medida completa de impacto ou criticidade.

## Relação com as referências da atividade

- SATDBailiff, DebtViz e TagDebt inspiram a identificação de dívida autoadmitida.
- VisminerTD inspira o uso do histórico do repositório.
- AnaConDebt inspira a apresentação de exposição e prioridade para apoiar a triagem.

O diferencial da proposta é combinar identificação, classificação e contexto de evolução em um único item de triagem, preservando a evidência que permite revisão humana.
