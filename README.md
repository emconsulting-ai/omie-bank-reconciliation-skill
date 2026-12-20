# Conciliação bancária no Omie — Agent Skill

> **English summary:** An Agent Skill (Claude) for finance teams of Brazilian SMBs that use the Omie ERP. It reconciles bank statements with issued and received invoices (NF-e) and with prior months' history, classifies each transaction (category, cost type, department, project), fills Omie's "Contas Pagas" bulk-import spreadsheet, and runs pre-upload checks (totals per account, required fields, values that must match the support tabs exactly, duplicates, inter-account transfers, items flagged [CONFIRMAR]). It never invents a category, project split or invoice match: when in doubt it flags the line for a human. All examples are fictitious.

## O que faz

1. **Lê os extratos** (OFX/CSV/Excel/PDF), normaliza as linhas e confere saldo inicial + entradas − saídas = saldo final.
2. **Confronta com as notas fiscais** emitidas e recebidas (valor bruto ou líquido de retenções, contraparte, data, parcelas) e marca cada linha como *Casado com NF*, *Sem NF* ou *Divergente*.
3. **Classifica** cada saída em categoria, tipo de custo, departamento e projeto/obra, repetindo o que o histórico já definiu e mostrando a origem de cada classificação.
4. **Preenche a planilha de importação Contas Pagas** do Omie (cópia do modelo da empresa, preservando abas de apoio e validações).
5. **Confere antes do upload** com `scripts/conferir_contas_pagas.py` e devolve as pendências agrupadas por quem decide, as divergências e o checklist de fechamento.

O upload no Omie e a conciliação na tela do Omie ficam com o usuário; a skill devolve o passo a passo.

## Como usar como skill no Claude

1. Baixe este repositório e adicione a pasta como skill no Claude (Configurações → Capabilities → Skills), ou copie-a para `~/.claude/skills/` no Claude Code.
2. Anexe os extratos do mês, os relatórios de NFs emitidas e recebidas, a planilha Contas Pagas do mês anterior e o modelo do Omie, e peça: *"concilia novembro e preenche o Contas Pagas"*.

Teste rápido do verificador com os arquivos fictícios:

```bash
pip install openpyxl
python3 examples/make_examples.py
python3 scripts/conferir_contas_pagas.py --planilha examples/CONTAS_PAGAS_OMIE_EXEMPLO.xlsx \
    --extrato examples/extrato_normalizado_exemplo.csv --projetos examples/projetos_historico_exemplo.txt
```

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `SKILL.md` | procedimento completo (entradas, casamento com NF, classificação, preenchimento, divergências, fechamento) |
| `scripts/conferir_contas_pagas.py` | conferência da planilha antes do upload |
| `examples/make_examples.py` | gera planilha, extrato e lista de projetos fictícios |
| `examples/CONTAS_PAGAS_OMIE_EXEMPLO.xlsx` | planilha simplificada fictícia (não é o modelo oficial do Omie) |
| `examples/extrato_normalizado_exemplo.csv` | extrato normalizado fictício |
| `examples/projetos_historico_exemplo.txt` | lista fictícia de projetos do histórico |

As letras de coluna seguem o modelo de importação de Contas Pagas usado na versão original; se o modelo da sua conta Omie for diferente, ajuste o dicionário `COL` do script e a tabela da Etapa 4 do `SKILL.md`.

## Privacidade

Versão open source, generalizada e anonimizada de uma skill usada em produção. Não contém nomes de empresa, bancos, clientes, fornecedores, projetos, categorias próprias nem valores reais: todos os exemplos são **fictícios** e o CNPJ é `00.000.000/0001-00`. Não versione extratos, notas ou planilhas reais.

Omie é marca de seus respectivos titulares; este projeto não é afiliado ao Omie.

## Sobre a Movimento.ai

A [Movimento.ai](https://www.movimento.ai) ajuda empresas a colocar IA para trabalhar no dia a dia: skills e agentes para financeiro, DP, jurídico e operações, treinamentos e governança de IA. Quer automatizar o fechamento do seu financeiro? [Agende uma conversa de 30 minutos](https://calendly.com/eniomoraes/30min).

## Licença

MIT — veja [LICENSE](LICENSE).
