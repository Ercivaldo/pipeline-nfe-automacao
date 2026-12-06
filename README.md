# Pipeline de NF-e: da extração ao relatório por e-mail

Projeto de portfólio que simula um fluxo completo de automação com notas fiscais eletrônicas (NF-e): coleta automática de XMLs em um portal, organização em pastas, consolidação dos dados e envio de um relatório diário por e-mail, com gráfico.

> **Aviso:** todos os dados deste projeto são **fictícios**. Os XMLs são gerados por um script, com CNPJs e nomes inventados, e **não são documentos fiscais válidos**.

## Status
🚧 Em construção. Fase atual: **0. Preparação**

## Fluxo previsto
1. **Gerador de dados:** cria NF-e fictícias em XML
2. **Portal fictício:** site com login, filtro por data e download
3. **Robô (Selenium):** acessa o portal e baixa os XMLs do dia
4. **Organização e consolidação:** pastas por data, leitura com Pandas e planilha consolidada
5. **Relatório por e-mail:** gráfico das notas do dia anterior no corpo da mensagem

## Tecnologias
Python • Pandas • Selenium • Flask • Matplotlib

## Autor
Ercivaldo Costa, Analista de Dados | Brasília, DF