---
name: omie-bank-reconciliation
description: "Concilia extratos bancários com notas fiscais emitidas e recebidas e com o histórico de meses anteriores, classifica cada lançamento (categoria, tipo de custo, departamento, projeto/obra) e preenche a planilha de importação Contas Pagas do ERP Omie, com conferência de somas por conta, pendências [CONFIRMAR] e checklist de fechamento do mês. Use ao pedir para conciliar extratos, fechar o mês no Omie, montar/preencher a planilha Contas Pagas ou classificar lançamentos bancários."
---

# Conciliação bancária no Omie

Use esta skill quando o usuário pedir para conciliar extratos, montar ou preencher a planilha de importação Contas Pagas do Omie, classificar lançamentos bancários (categoria, tipo de custo, departamento, projeto/obra) ou fechar o mês das contas da empresa.

## O que a skill entrega

1. **Planilha de trabalho** (`AAAA-MM_Conciliacao_Trabalho.xlsx`): todas as linhas dos extratos, com o casamento com NF, o Status e a classificação proposta.
2. **Planilha de importação preenchida** (`CONTAS_PAGAS_OMIE_AAAA-MM.xlsx`): uma cópia do modelo do Omie, com as saídas classificadas e pronta para o upload.
3. **Relatório de pendências e fechamento** (no chat, ou em .xlsx/.docx se pedirem): linhas com `[CONFIRMAR]`, divergências, conferência de somas e o checklist de fechamento.

O upload no Omie (4.3) e a conciliação na tela do Omie (4.4) ficam com o usuário. A skill não acessa o internet banking nem o Omie: ela trabalha com os arquivos que o usuário fornece e devolve o passo a passo dessas etapas.

## Entradas necessárias

Peça o que faltar antes de começar:

- Extratos do período de todas as contas (OFX e/ou Excel/CSV/PDF), com saldo inicial e final de cada uma.
- Relatório de NFs **emitidas** no período (saídas, faturamento).
- Relatório de NFs **recebidas** no período (entradas, fornecedores).
- Planilhas Contas Pagas dos meses anteriores já importadas (o **histórico de conciliação**).
- Planilha modelo Contas Pagas baixada do Omie da empresa, com as abas de apoio (ex.: CATEGORIAS, VENDEDORES - CDC, DEPARTAMENTOS).
- O período, que começa no dia seguinte à última conciliação fechada.

Se o modelo não vier, use as abas de apoio da planilha do mês anterior. Nunca invente valores de lista.

## Etapa 1 — Ler os extratos

1. Leia cada extrato e normalize as linhas em: data, banco, histórico (texto original do banco), valor, tipo (entrada ou saída), CNPJ/CPF quando aparecer no histórico.
2. Registre o saldo inicial e o final de cada conta. Confira: saldo inicial + entradas − saídas = saldo final. Se não bater, o extrato está incompleto: avise antes de seguir.
3. Nomes padrão dos arquivos: `AAAA-MM_Banco_Extrato.ofx` (ex.: `2026-11_BancoA_Extrato.ofx`).

## Etapa 2 — Confrontar com as notas fiscais

Para cada linha:

- **Entrada**: procure a NF emitida pela empresa com o mesmo cliente e o mesmo valor, ou o valor líquido de retenções.
- **Saída**: procure a NF recebida com o mesmo fornecedor e o mesmo valor.

Critérios de casamento:

| Critério | Como verificar |
|---|---|
| Valor | Igual ao da nota, ou ao líquido depois de ISS, INSS, IR e PIS/COFINS/CSLL retidos |
| Contraparte | CNPJ/CPF ou nome no histórico bancário igual ao da nota |
| Data | Pagamento ou recebimento perto do vencimento da nota |
| Parcelas | Uma nota pode gerar várias linhas, e várias notas podem sair num único pagamento |

Preencha a coluna **Status** da planilha de trabalho:

| Status | Significado | Próximo passo |
|---|---|---|
| Casado com NF | Movimento e nota batem | Classificar pela nota e pelo histórico |
| Sem NF | Tarifa, imposto, transferência entre contas, folha, aplicação | Classificar pelo histórico ou manualmente |
| Divergente | Valor ou contraparte não batem | Tratar como divergência (seção Divergências) |

Nunca force um casamento. Se houver dúvida entre duas notas, marque `[CONFIRMAR]` e liste as duas.

## Etapa 3 — Classificar

Cada lançamento recebe quatro classificações:

| Classificação | Coluna no modelo | Valores aceitos | Fonte principal |
|---|---|---|---|
| Categoria | E — Categoria * | Aba CATEGORIAS (ex.: MATERIAL DE OBRA, SERVIÇOS DE TERCEIROS, TARIFAS BANCÁRIAS) | Natureza da nota + histórico |
| Tipo de custo | H — Vendedor | Aba VENDEDORES - CDC (ex.: CUSTO FIXO, CUSTO VARIAVEL, INVESTIMENTO, GERENCIAL) | Histórico do fornecedor |
| Departamento / setor | AY — DEPARTAMENTO | Aba DEPARTAMENTOS (ex.: 001 - COMERCIAL, 003 - OPERACOES, 005 - ADMINISTRATIVO) | Histórico + usuário |
| Obra | I — Projeto | Nome completo do projeto, como cadastrado no Omie (ex.: P001 OBRA EXEMPLO) | NF + usuário |

O modelo usa o campo **Vendedor como centro de custo** (tipo de custo).

Ordem de decisão para cada linha:

1. Procure o histórico do extrato (coluna C) ou o CNPJ/CPF do fornecedor nas planilhas dos meses anteriores.
2. Se achar, copie Categoria, Vendedor, DEPARTAMENTO e, quando o fornecedor for exclusivo de uma obra, o Projeto. Indique de qual mês veio a classificação.
3. Leia a NF para confirmar ou identificar a obra (endereço, descrição do serviço, pedido de compra).
4. Se o pagamento cobrir mais de uma obra, divida em uma linha por obra, cada uma com o seu valor. Sem a proporção, marque `[CONFIRMAR]` e não invente o rateio.
5. Sem histórico e sem nota que indique a obra, a linha vai para preenchimento manual: deixe o campo vazio e marque `[CONFIRMAR]` com uma sugestão, se houver uma razoável.

Regras de grafia:

- Escreva os valores **exatamente** como nas abas de apoio (ex.: "003 - OPERACOES", nunca "003-OPERACOES").
- O Projeto precisa ser idêntico a um projeto já existente. O Omie cria um projeto novo quando o nome não existe, então um erro de digitação gera uma obra duplicada. Compare com a lista de projetos do histórico e sinalize qualquer nome que não apareça lá.

## Etapa 4 — Preencher a planilha de importação

Trabalhe numa cópia do modelo (`CONTAS_PAGAS_OMIE_AAAA-MM.xlsx`). Não altere ordem, nome ou formato das colunas, e não mexa nas linhas 2 e 3 (instruções e cabeçalho). Mantenha as abas de apoio.

Uma linha por **movimento de saída** do extrato. Campos com * são obrigatórios.

| Coluna | Campo | Como preencher |
|---|---|---|
| C | (apoio, sem título) | Histórico da linha do extrato, copiado do banco |
| D | Fornecedor * | CNPJ ou CPF do fornecedor (ou razão social) |
| E | Categoria * | Valor da aba CATEGORIAS |
| F | Conta Corrente * | Nome da conta como cadastrada no Omie |
| G | Valor da Conta * | Valor bruto, positivo, sem descontos ou retenções |
| H | Vendedor | Tipo de custo, da aba VENDEDORES - CDC |
| I | Projeto | Obra, com o nome completo do projeto |
| J e K | Data de Emissão | Data do documento; sem nota, a data do extrato |
| L | Data de Vencimento * | Data do débito no extrato |
| M | Data de Previsão | Data do débito no extrato |
| N | Data do Pagamento | Data do débito no extrato |
| O | Valor do Pagamento | Valor que saiu do banco (com juros, multa e desconto) |
| P a R | Juros, Multa, Desconto | Só quando o valor pago for diferente do valor da conta |
| S | Data de Conciliação | Em branco (a conciliação é feita na tela do Omie) |
| T | Observações | Detalhe útil (veículo, local da obra) e, se for o caso, `[CONFIRMAR]: motivo` |
| Z | Nota Fiscal | Número da nota casada na Etapa 2 |
| AY | DEPARTAMENTO | Valor da aba DEPARTAMENTOS |

Use `openpyxl` para escrever no arquivo do modelo, preservando as abas, as validações de dados e os formatos. Datas como data real (exibidas dd/mm/aaaa) e valores como número, nunca como texto.

### Conferência antes de entregar

Normalize o extrato em CSV (`data;conta;historico;valor;tipo`) e rode:

```
python3 scripts/conferir_contas_pagas.py --planilha CONTAS_PAGAS_OMIE_AAAA-MM.xlsx \
    --extrato extrato_normalizado.csv --projetos projetos_historico.txt
```

Reporte cada item:

1. Soma da coluna O = total de saídas do extrato no período, **por conta**.
2. Nenhuma linha sem Fornecedor, Categoria, Conta Corrente ou DEPARTAMENTO (as com `[CONFIRMAR]` vão listadas à parte).
3. Datas em formato de data e valores numéricos.
4. Categoria, Vendedor, DEPARTAMENTO e Projeto existem nas abas de apoio ou no histórico, com a grafia exata.
5. Nenhuma linha duplicada (mesma data, conta, valor e histórico).

## Etapas que ficam com o usuário (instruções a devolver)

**4.3 Enviar ao Omie**: na tela de importação, enviar o arquivo; ler o relatório de validação (linhas recusadas costumam ter categoria, departamento, projeto ou fornecedor não cadastrado); corrigir e reenviar **só** as linhas recusadas, para não duplicar. Se o usuário trouxer o relatório de recusas, a skill corrige essas linhas e gera um arquivo só com elas.

**4.4 Conciliar**: em Finanças, abrir a Conciliação Bancária de cada conta; importar o OFX do período; aceitar as sugestões do Omie conferindo valor e data; para linhas sem sugestão, localizar o lançamento ou criá-lo com a classificação da Etapa 3. Repetir para todas as contas.

## Preenchimento manual: quem decide

| Situação | Campo | Quem decide |
|---|---|---|
| Fornecedor ou cliente novo, sem histórico | Categoria, departamento, setor | Financeiro, com o gestor da área |
| Nota sem indicação de obra | Projeto | Engenheiro ou gestor da obra |
| Pagamento que atende várias obras | Rateio por projeto (% ou valor) | Gestor das obras |
| Movimento sem nota (tarifa, imposto, folha, transferência) | Categoria e departamento | Financeiro |
| Divergência de valor (juros, multa, desconto, retenção) | Categoria da diferença | Financeiro |

No relatório de pendências, agrupe as linhas `[CONFIRMAR]` por quem decide, para o usuário encaminhar de uma vez. Se faltar uma opção nas abas de apoio, diga que ela precisa ser cadastrada no Omie antes da importação.

## Divergências

| Divergência | Causa provável | Tratamento |
|---|---|---|
| Recebido menor que a nota | Retenções (ISS, INSS, IR, CSRF) ou desconto | Lançar a retenção na categoria de impostos retidos |
| Pago maior que a nota | Juros ou multa por atraso | Lançar a diferença em juros/multas pagos (colunas P e Q) |
| Movimento sem nota localizada | Nota não lançada ou não recebida | Pedir a nota ao fornecedor ou à área; manter pendente |
| Lançamento no Omie sem linha no extrato | Duplicidade ou pagamento não realizado | Excluir a duplicidade ou reprogramar o título |
| Transferência entre contas da própria empresa | Movimento interno | Lançar como transferência entre contas, sem categoria de custo, e **fora** da planilha Contas Pagas |

Para identificar transferências internas, procure no mesmo dia (ou D+1) uma saída numa conta e uma entrada de mesmo valor em outra.

## Fechamento

Só declare o período fechado quando o saldo do Omie bater com o saldo final do extrato em todas as contas. Devolva este checklist com o status de cada item:

- [ ] Extratos de todas as contas cobrem o período inteiro
- [ ] Todas as linhas do extrato têm Status e classificação (ou `[CONFIRMAR]`)
- [ ] Nenhum lançamento sem categoria, departamento ou projeto (quando for custo de obra)
- [ ] Soma das saídas por conta = soma da coluna O
- [ ] Saldo do Omie = saldo final do extrato em cada conta (confirmado pelo usuário depois da 4.4)
- [ ] Pendências listadas com responsável e prazo
- [ ] A planilha do mês fica como histórico do mês seguinte
- [ ] Arquivos salvos na pasta do mês

## Princípios

- Repetir o que o histórico já definiu; decidir manualmente só o que é novo.
- Nunca inventar categoria, projeto, rateio ou casamento com NF: na dúvida, `[CONFIRMAR]`.
- Mostrar sempre a origem de cada classificação (histórico de qual mês, NF número tal, ou sugestão).
- Responder em português.
