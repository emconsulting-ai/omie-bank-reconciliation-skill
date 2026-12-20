#!/usr/bin/env python3
"""Gera arquivos de exemplo FICTÍCIOS: um modelo simplificado de Contas Pagas já preenchido,
um extrato normalizado e uma lista de projetos do histórico. Não é o modelo oficial do Omie:
use sempre a planilha modelo baixada da sua conta Omie."""
import os, datetime as dt, openpyxl
from openpyxl.utils import column_index_from_string as ci

H = os.path.dirname(os.path.abspath(__file__))
wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Contas Pagas"
ws["A1"] = "EXEMPLO FICTÍCIO — modelo simplificado"
ws["A2"] = "Linha de instruções do modelo (não alterar)"
cab = {"C": "", "D": "Fornecedor *", "E": "Categoria *", "F": "Conta Corrente *", "G": "Valor da Conta *", "H": "Vendedor",
       "I": "Projeto", "J": "Data de Emissão", "L": "Data de Vencimento *", "M": "Data de Previsão", "N": "Data do Pagamento",
       "O": "Valor do Pagamento", "T": "Observações", "Z": "Nota Fiscal", "AY": "DEPARTAMENTO"}
for c, t in cab.items():
    ws.cell(3, ci(c), t)
d = dt.date
linhas = [
    ("PIX FORNECEDOR ALFA", "00.000.000/0001-00", "MATERIAL DE OBRA", "Banco A", 1500.00, "CUSTO VARIAVEL", "P001 OBRA EXEMPLO 1", d(2026, 11, 3), 1500.00, "", "1234", "003 - OPERACOES"),
    ("TARIFA PACOTE SERVICOS", "BANCO A S.A.", "TARIFAS BANCARIAS", "Banco A", 59.90, "CUSTO FIXO", "", d(2026, 11, 5), 59.90, "", "", "005 - ADMINISTRATIVO"),
    ("BOLETO FORNECEDOR BETA", "00.000.000/0002-00", "SERVICOS DE TERCEIROS", "Banco B", 800.00, "CUSTO VARIAVEL", "P002 OBRA NOVA", d(2026, 11, 10), 812.00, "[CONFIRMAR]: obra não indicada na NF", "5678", "003 - OPERACOES"),
]
for i, (hist, forn, cat, conta, val, vend, proj, data, pago, obs, nf, dep) in enumerate(linhas, 4):
    for c, v in zip("C D E F G H I J L M N O T Z AY".split(), (hist, forn, cat, conta, val, vend, proj or None, data, data, data, data, pago, obs or None, nf or None, dep)):
        ws.cell(i, ci(c), v).number_format = "DD/MM/YYYY" if isinstance(v, dt.date) else "General"
for aba, vals in {"CATEGORIAS": ["MATERIAL DE OBRA", "TARIFAS BANCARIAS", "SERVICOS DE TERCEIROS", "IMPOSTOS RETIDOS", "JUROS E MULTAS PAGOS"],
                  "VENDEDORES - CDC": ["CUSTO FIXO", "CUSTO VARIAVEL", "INVESTIMENTO", "GERENCIAL"],
                  "DEPARTAMENTOS": ["001 - COMERCIAL", "003 - OPERACOES", "005 - ADMINISTRATIVO"]}.items():
    s = wb.create_sheet(aba)
    for v in vals:
        s.append([v])
wb.save(os.path.join(H, "CONTAS_PAGAS_OMIE_EXEMPLO.xlsx"))
open(os.path.join(H, "extrato_normalizado_exemplo.csv"), "w", encoding="utf-8").write(
    "data;conta;historico;valor;tipo\n"
    "2026-11-03;Banco A;PIX FORNECEDOR ALFA;1500,00;saida\n"
    "2026-11-05;Banco A;TARIFA PACOTE SERVICOS;59,90;saida\n"
    "2026-11-07;Banco A;TED MESMA TITULARIDADE;2000,00;saida\n"
    "2026-11-07;Banco B;TED MESMA TITULARIDADE;2000,00;entrada\n"
    "2026-11-10;Banco B;BOLETO FORNECEDOR BETA;812,00;saida\n"
    "2026-11-12;Banco B;RECEBIMENTO CLIENTE GAMA;3000,00;entrada\n")
open(os.path.join(H, "projetos_historico_exemplo.txt"), "w", encoding="utf-8").write("P001 OBRA EXEMPLO 1\nP003 OBRA EXEMPLO 3\n")
print("exemplos gerados em", H)
