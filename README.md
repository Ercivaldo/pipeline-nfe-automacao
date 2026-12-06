# Pipeline de NF-e: automação de recebimento e BI de compras

> Estudo de caso completo, com dados fictícios: da coleta automática das notas fiscais ao painel de indicadores de compras e contas a pagar.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Status](https://img.shields.io/badge/status-em%20desenvolvimento-yellow)
![Dados](https://img.shields.io/badge/dados-100%25%20fict%C3%ADcios-blue)

> **Aviso:** todos os dados deste projeto são **fictícios**. Os XMLs são gerados por um script, com CNPJs e nomes inventados, e **não são documentos fiscais válidos**.

## Visão geral

Este projeto simula, de ponta a ponta, o que acontece com as notas fiscais de compra de uma empresa: **baixar** as NF-e emitidas contra ela, **organizar** os arquivos, **consolidar** os dados, **avisar** o responsável todos os dias e, a partir da mesma base, **analisar** fornecedores, produtos, preços e contas a pagar em um painel de BI.

Combina duas frentes de trabalho que costumam andar separadas:

- **Automação:** Python, Selenium e Pandas eliminam o trabalho manual de coleta e conferência.
- **Inteligência de negócio:** Power BI transforma a base consolidada em indicadores para decisão.

## O estudo de caso

### Cenário
A **Horizonte Autopeças Comercial Ltda** (empresa fictícia, de Brasília) compra peças de 13 fornecedores. Por ano, chegam cerca de 3 mil notas fiscais emitidas contra ela, e todas precisam ser levadas ao financeiro para pagamento.

### O problema
- As notas ficam espalhadas em portais de fornecedores e precisam ser baixadas uma a uma.
- Uma nota que não chega ao financeiro vira pagamento atrasado, com juros e multa.
- Sem uma base consolidada, a diretoria não enxerga quem são os maiores fornecedores, quanto os preços subiram nem quanto está vencido.

### A solução
Um fluxo automatizado que baixa as notas, organiza os arquivos por data, consolida os dados em uma base única e envia um relatório diário por e-mail. Essa mesma base alimenta um painel de BI com os indicadores de compras e de contas a pagar.

## Arquitetura

```mermaid
flowchart LR
    A["Gerador de NF-e<br/>(XMLs fictícios)"] --> B["Portal fictício<br/>(Flask)"]
    B --> C["Robô<br/>(Selenium)"]
    C --> D["Organização<br/>(pastas por data)"]
    D --> E["Consolidação<br/>(Pandas)"]
    E --> F["Relatório diário<br/>(e-mail com gráfico)"]
    E --> G["Contas a pagar<br/>(simulado)"]
    E --> H["Power BI<br/>(indicadores)"]
    G --> H
```

## Perguntas de negócio que o BI vai responder

1. Quais são os **maiores fornecedores** e quanto concentram do total comprado?
2. Quais **categorias e produtos** mais compramos?
3. Como o **preço de cada produto varia mês a mês**? Qual fornecedor cobra menos pelo mesmo item?
4. Qual o **status das contas**: em dia, a vencer ou vencidas? Quanto está em atraso e há quantos dias?
5. Qual o **prazo médio de pagamento** e como ficam os vencimentos das próximas semanas?

## Os dados

Todos os dados são sintéticos e gerados por `src/gerar_nfe.py`, com a estrutura de uma NF-e real (namespace, chave de acesso de 44 dígitos, itens, totais e duplicatas):

- **13 fornecedores** com volumes muito diferentes (poucos grandes, muitos pequenos) e especializados em categorias.
- **39 produtos em 9 categorias**, como freios, suspensão, filtros, elétrica e pneus.
- **Cerca de 3 mil notas por ano**, com sazonalidade (mais compras no fim do ano).
- **Preços que variam ao longo do ano**: tendência, oscilação mensal e reajustes pontuais, e cada fornecedor cobra um pouco diferente pelo mesmo item.
- **Duplicatas com vencimento** (à vista ou em até 3 parcelas), que permitem separar notas vencidas e a vencer.
- **Segurança dos dados:** os CNPJs são gerados com dígito verificador propositalmente inválido e as notas são marcadas como ambiente de testes, sem valor fiscal.

O status de pagamento **não existe no XML**: a nota informa quando deve ser paga, não se foi paga. Por isso a Fase 6 gera uma tabela de contas a pagar simulada, como o sistema do financeiro faria.

## Roadmap

| Fase | Entrega | Status |
|---|---|---|
| 1 | Gerador de NF-e fictícias (ano completo, 13 fornecedores, duplicatas, preços variáveis) | ✅ Concluída |
| 2 | Portal fictício em Flask (login, filtro por data e fornecedor, download do XML) | 🔜 Próxima |
| 3 | Robô em Selenium que acessa o portal e baixa as notas do dia | 📋 Planejada |
| 4 | Organização em pastas por data e consolidação com Pandas | 📋 Planejada |
| 5 | Relatório diário por e-mail, com gráfico no corpo da mensagem | 📋 Planejada |
| 6 | Contas a pagar simuladas e modelo de dados para o BI | 📋 Planejada |
| 7 | Dashboards em Power BI e conclusões do estudo de caso | 📋 Planejada |
| 8 | Acabamento: execução única, agendamento, testes e documentação | 📋 Planejada |

## Estrutura do repositório

```
├── src/
│   ├── gerar_nfe.py        ✅ Gerador de NF-e fictícias
│   ├── portal/             🔜 Portal fictício (Flask)
│   ├── robo/               📋 Robô de download (Selenium)
│   ├── processamento/      📋 Organização e consolidação (Pandas)
│   └── relatorio/          📋 E-mail diário com gráfico
├── bi/                     📋 Dashboards Power BI e documentação do modelo
├── docs/                   📋 Diagramas e capturas de tela
├── data/                   Gerada localmente (fora do Git)
└── README.md
```

## Como executar

Requisitos: Python 3.9 ou superior.

**Gerar os dados fictícios**

```bash
python src/gerar_nfe.py --limpar
```

Cria cerca de 3 mil NF-e em `data/xml_origem/`, de 1º de janeiro até hoje. Use `--inicio`, `--fim` e `--por-dia` para mudar o período e o volume. A pasta `data/` não é enviada ao GitHub, porque pode ser recriada a qualquer momento.

As instruções das demais etapas serão acrescentadas a cada fase concluída.

## Decisões técnicas

- **XML com a estrutura real da NF-e** (namespaces, chave de acesso com dígito verificador), para que o código de leitura funcione como funcionaria com notas verdadeiras.
- **`Decimal` nos valores em reais**, para evitar erros de arredondamento.
- **Dados reproduzíveis:** o parâmetro `--semente` faz o gerador produzir sempre o mesmo conjunto.
- **Separação entre nota e pagamento:** o XML traz a obrigação (vencimento), e o pagamento vem de outra fonte, como na vida real.
- **Segredos fora do código:** senhas ficam em arquivo `.env`, ignorado pelo Git.
- **Fluxo de trabalho com Git:** uma branch por fase, integrada à `main` por Pull Request.

## Tecnologias

Python • Selenium • Flask • Pandas • Matplotlib • Power BI (DAX, Power Query) • Git e GitHub

## Autor

**Ercivaldo Costa**, Analista de Dados | Brasília, DF
[GitHub](https://github.com/Ercivaldo) • ercivaldo@gmail.com