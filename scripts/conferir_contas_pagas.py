#!/usr/bin/env python3
"""Confere a planilha de importação "Contas Pagas" do Omie antes do upload.

Checagens (as mesmas da seção "Conferência antes de entregar" do SKILL.md):
  1. Soma do Valor do Pagamento (coluna O) por Conta Corrente = total de saídas do extrato no período.
  2. Campos obrigatórios preenchidos: Fornecedor, Categoria, Conta Corrente, Valor da Conta, Vencimento, DEPARTAMENTO.
  3. Datas como data e valores como número (nunca texto).
  4. Categoria, Vendedor (tipo de custo) e DEPARTAMENTO existem nas abas de apoio, com a grafia exata;
     Projeto existe na lista de projetos conhecidos (histórico), senão o Omie cria uma obra duplicada.
  5. Nenhuma linha duplicada (mesma data, conta, valor e histórico).
  Também lista as linhas com [CONFIRMAR] e possíveis transferências entre contas no extrato.

Uso:
  python3 scripts/conferir_contas_pagas.py --planilha CONTAS_PAGAS_OMIE_AAAA-MM.xlsx \
      --extrato extrato_normalizado.csv [--projetos projetos_historico.txt]

O extrato normalizado é um CSV (separador ;) com: data;conta;historico;valor;tipo   (tipo = entrada|saida, data AAAA-MM-DD)
"""
import argparse, csv, datetime as dt, sys
from collections import defaultdict
from decimal import Decimal
import openpyxl
from openpyxl.utils import column_index_from_string as ci

COL = {"historico": "C", "fornecedor": "D", "categoria": "E", "conta": "F", "valor_conta": "G", "vendedor": "H",
       "projeto": "I", "emissao": "J", "vencimento": "L", "pagamento_data": "N", "valor_pago": "O", "obs": "T",
       "nf": "Z", "departamento": "AY"}
OBRIG = ["fornecedor", "categoria", "conta", "valor_conta", "vencimento", "departamento"]
APOIO = {"categoria": "CATEGORIAS", "vendedor": "VENDEDORES - CDC", "departamento": "DEPARTAMENTOS"}


def dec(v):
    return Decimal(str(v)).quantize(Decimal("0.01"))


def lista_apoio(wb, aba):
    if aba not in wb.sheetnames:
        return None
    return {str(c).strip() for r in wb[aba].iter_rows(values_only=True) for c in r if c not in (None, "")}


def linha_cabecalho(ws):
    for r in range(1, 15):
        if any(str(ws.cell(r, c).value or "").startswith("Fornecedor") for c in range(1, 15)):
            return r
    return 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--planilha", required=True)
    ap.add_argument("--extrato", required=True)
    ap.add_argument("--projetos")
    ap.add_argument("--aba", help="aba de dados (padrão: a primeira)")
    a = ap.parse_args()

    wb = openpyxl.load_workbook(a.planilha)
    ws = wb[a.aba] if a.aba else wb.worksheets[0]
    h = linha_cabecalho(ws)
    achados = defaultdict(list)
    linhas = []
    for r in range(h + 1, ws.max_row + 1):
        d = {k: ws.cell(r, ci(c)).value for k, c in COL.items()}
        if all(v in (None, "") for v in d.values()):
            continue
        d["_linha"] = r
        linhas.append(d)

    apoio = {k: lista_apoio(wb, aba) for k, aba in APOIO.items()}
    projetos = None
    if a.projetos:
        projetos = {l.strip() for l in open(a.projetos, encoding="utf-8") if l.strip()}

    vistos = {}
    pagos = defaultdict(Decimal)
    for d in linhas:
        r = d["_linha"]
        for k in OBRIG:
            if d[k] in (None, ""):
                achados["2. Campo obrigatório vazio"].append(f"linha {r}: {k}")
        for k in ("vencimento", "pagamento_data", "emissao"):
            if d[k] not in (None, "") and not isinstance(d[k], (dt.date, dt.datetime)):
                achados["3. Data gravada como texto"].append(f"linha {r}: {k} = {d[k]!r}")
        for k in ("valor_conta", "valor_pago"):
            if d[k] not in (None, "") and not isinstance(d[k], (int, float)):
                achados["3. Valor gravado como texto"].append(f"linha {r}: {k} = {d[k]!r}")
        for k, valores in apoio.items():
            if valores is not None and d[k] not in (None, "") and str(d[k]).strip() not in valores:
                achados["4. Valor fora das abas de apoio"].append(f"linha {r}: {k} = {d[k]!r}")
        if projetos is not None and d["projeto"] not in (None, "") and str(d["projeto"]).strip() not in projetos:
            achados["4. Projeto não encontrado no histórico (risco de obra duplicada)"].append(f"linha {r}: {d['projeto']!r}")
        chave = (str(d["pagamento_data"]), d["conta"], str(d["valor_pago"]), str(d["historico"]))
        if chave in vistos:
            achados["5. Linha duplicada"].append(f"linhas {vistos[chave]} e {r}")
        vistos[chave] = r
        if "[CONFIRMAR]" in str(d["obs"] or ""):
            achados["Pendências [CONFIRMAR]"].append(f"linha {r}: {d['obs']}")
        if isinstance(d["valor_pago"], (int, float)):
            pagos[str(d["conta"])] += dec(d["valor_pago"])

    saidas = defaultdict(Decimal)
    movs = []
    with open(a.extrato, encoding="utf-8-sig") as f:
        for m in csv.DictReader(f, delimiter=";"):
            m["valor"] = dec(m["valor"].replace(".", "").replace(",", ".") if "," in m["valor"] else m["valor"])
            m["data"] = dt.date.fromisoformat(m["data"])
            movs.append(m)
    # transferências entre contas: saída numa conta e entrada do mesmo valor em outra, mesmo dia ou D+1
    transf = set()
    for s in (m for m in movs if m["tipo"] == "saida"):
        for e in (m for m in movs if m["tipo"] == "entrada"):
            if e["conta"] != s["conta"] and e["valor"] == s["valor"] and 0 <= (e["data"] - s["data"]).days <= 1:
                transf.add(id(s))
                achados["Possível transferência entre contas (fica fora do Contas Pagas)"].append(
                    f"{s['data']} {s['conta']} → {e['conta']}: {s['valor']} ({s['historico']})")
                break
    for m in movs:
        if m["tipo"] == "saida" and id(m) not in transf:
            saidas[m["conta"]] += m["valor"]
    for conta in sorted(set(saidas) | set(pagos)):
        ok = saidas[conta] == pagos[conta]
        msg = f"{conta}: extrato {saidas[conta]} × planilha {pagos[conta]}" + ("" if ok else f" → diferença {saidas[conta] - pagos[conta]}")
        achados["1. Soma por conta " + ("(OK)" if ok else "(DIVERGENTE)")].append(msg)

    print(f"Planilha: {a.planilha} | {len(linhas)} linhas de dados (cabeçalho na linha {h})")
    for k in sorted(achados):
        print(f"\n## {k} ({len(achados[k])})")
        for x in achados[k]:
            print("  -", x)
    bloqueia = any(k.startswith(("2.", "3.", "5.")) or "DIVERGENTE" in k for k in achados)
    print("\nRESULTADO:", "CORRIGIR ANTES DO UPLOAD" if bloqueia else "pronto para revisão do usuário")
    sys.exit(1 if bloqueia else 0)


if __name__ == "__main__":
    main()
