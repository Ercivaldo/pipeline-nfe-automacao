# Pipeline de NF-e: da extração ao relatório por e-mail

Projeto de portfólio que simula um fluxo completo de automação com notas fiscais eletrônicas (NF-e): coleta automática de XMLs em um portal, organização em pastas, consolidação dos dados e envio de um relatório diário por e-mail, com gráfico.

> **Aviso:** todos os dados deste projeto são **fictícios**. Os XMLs são gerados por um script, com CNPJs e nomes inventados, e **não são documentos fiscais válidos**.

## Contexto
A empresa fictícia **Horizonte Autopeças Comercial Ltda** compra peças de 13 fornecedores. Todas as NF-e emitidas contra ela precisam chegar ao financeiro para pagamento. Este projeto automatiza esse caminho: baixa as notas em um portal, organiza os XMLs, consolida os dados e envia um relatório diário por e-mail.

A mesma base de XMLs alimenta o próximo projeto do portfólio: um BI de compras (fornecedores, produtos, variação de preços e contas a pagar).

## Status
🚧 Em construção. Gerador de NF-e concluído (ano completo, com duplicatas e variação de preços).

## Fluxo previsto
1. **Gerador de dados:** cria NF-e fictícias de compras, com 13 fornecedores, duplicatas e preços que variam ao longo do ano
2. **Portal fictício:** site com login, filtro por data e download
3. **Robô (Selenium):** acessa o portal e baixa os XMLs do dia
4. **Organização e consolidação:** pastas por data, leitura com Pandas e planilha consolidada
5. **Relatório por e-mail:** gráfico das notas do dia anterior no corpo da mensagem

## Como gerar os dados fictícios
Requisitos: Python 3.9 ou superior (usa apenas a biblioteca padrão).

```bash
python src/gerar_nfe.py --limpar
```

Gera cerca de 3 mil NF-e, de 1º de janeiro até hoje, com 13 fornecedores, duplicatas com vencimento e preços que variam ao longo do ano. Use `--inicio`, `--fim` e `--por-dia` para mudar o período e o volume. Os XMLs ficam em `data/xml_origem/`, pasta que não é enviada ao GitHub.

## Tecnologias
Python • Pandas • Selenium • Flask • Matplotlib

## Autor
Ercivaldo Costa, Analista de Dados | Brasília, DF