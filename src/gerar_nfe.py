"""
Gerador de NF-e FICTÍCIAS (XML) para o projeto pipeline-nfe-automacao.

Cenário simulado: a empresa fictícia "Horizonte Autopecas Comercial Ltda"
compra peças de vários fornecedores. Todas as NF-e geradas são emitidas
CONTRA essa empresa e precisam chegar ao financeiro para pagamento.

As notas cobrem um período contínuo (por padrão, de 1º de janeiro do ano
atual até hoje) e trazem as informações de cobrança (duplicatas com
vencimento), usadas depois para análises de fornecedores, produtos, preços
e contas a pagar.

ATENÇÃO: os documentos NÃO têm valor fiscal. Empresas, CNPJs e valores são
inventados. Os CNPJs são gerados com dígito verificador propositalmente
INVÁLIDO, para que nunca coincidam com empresas reais.

Uso (na raiz do projeto):
    python src/gerar_nfe.py --limpar
    python src/gerar_nfe.py --inicio 2026-01-01 --fim 2026-12-31 --por-dia 12 --semente 42 --limpar
"""

import argparse
import random
import xml.etree.ElementTree as ET
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

NS = "http://www.portalfiscal.inf.br/nfe"
FUSO = timezone(timedelta(hours=-3))  # horário de Brasília

CODIGO_UF = {"SP": "35", "RJ": "33", "MG": "31", "GO": "52", "DF": "53",
             "PR": "41", "RS": "43", "BA": "29", "SC": "42"}

# Empresa que RECEBE as notas (destinatária)
DESTINATARIO = ("Horizonte Autopecas Comercial Ltda", "DF", "Brasilia")

# (nome, UF, município, categorias que vende, peso no volume de compras,
#  prazos de pagamento em dias, fator de preço do fornecedor)
FORNECEDORES = [
    ("Auto Pecas Aurora Ltda", "SP", "Sao Paulo", ["Freios", "Suspensao", "Filtros"], 14, (30, 60), 1.00),
    ("Distribuidora Vale Verde S.A.", "MG", "Belo Horizonte", ["Filtros", "Lubrificantes", "Motor"], 12, (28, 56), 0.98),
    ("Pneus Litoral Importadora Ltda", "RJ", "Rio de Janeiro", ["Pneus"], 11, (30, 60), 1.02),
    ("Freios e Suspensao Planalto Ltda", "GO", "Goiania", ["Freios", "Suspensao"], 10, (30,), 1.03),
    ("Lubrificantes Sul Brasil Ltda", "RS", "Porto Alegre", ["Lubrificantes"], 9, (45,), 0.97),
    ("Eletrica Central Autopecas Ltda", "PR", "Curitiba", ["Eletrica", "Iluminacao"], 8, (30,), 1.00),
    ("Baterias Nordeste Comercial Ltda", "BA", "Salvador", ["Eletrica"], 7, (30, 60, 90), 1.05),
    ("Motores e Correias Paulista Ltda", "SP", "Campinas", ["Motor"], 7, (30, 60), 1.04),
    ("Filtros Cerrado Industria Ltda", "DF", "Brasilia", ["Filtros"], 6, (21,), 0.96),
    ("Suspensao Serra Gaucha Ltda", "RS", "Caxias do Sul", ["Suspensao"], 5, (30, 60), 0.99),
    ("Iluminacao Veicular Brilhante Ltda", "SC", "Joinville", ["Iluminacao", "Acessorios"], 4, (28,), 1.00),
    ("Pecas Pesadas Triangulo Ltda", "MG", "Uberlandia", ["Motor", "Freios"], 3, (45,), 1.06),
    ("Acessorios Brasilia Auto Ltda", "DF", "Brasilia", ["Acessorios", "Iluminacao"], 2, (14,), 1.08),
]

SIGLA = {"Freios": "FRE", "Suspensao": "SUS", "Filtros": "FIL", "Eletrica": "ELE", "Pneus": "PNE",
         "Lubrificantes": "LUB", "Motor": "MOT", "Iluminacao": "ILU", "Acessorios": "ACE"}

# (categoria, descrição, NCM ilustrativo, preço-base, quantidade mínima, máxima)
PRODUTOS = [
    ("Freios", "Pastilha de freio dianteira", "87083090", 170, 4, 24),
    ("Freios", "Pastilha de freio traseira", "87083090", 140, 4, 20),
    ("Freios", "Disco de freio ventilado", "87083090", 260, 2, 16),
    ("Freios", "Fluido de freio DOT4 500ml", "38190000", 28, 12, 80),
    ("Freios", "Cilindro mestre de freio", "87083090", 420, 1, 6),
    ("Suspensao", "Amortecedor dianteiro", "87088000", 410, 2, 12),
    ("Suspensao", "Amortecedor traseiro", "87088000", 350, 2, 12),
    ("Suspensao", "Mola helicoidal", "73202090", 230, 2, 10),
    ("Suspensao", "Pivo de suspensao", "87088000", 85, 4, 24),
    ("Suspensao", "Bieleta da barra estabilizadora", "87088000", 45, 6, 40),
    ("Suspensao", "Coxim do amortecedor", "40169300", 65, 4, 30),
    ("Filtros", "Filtro de oleo", "84212300", 38, 30, 200),
    ("Filtros", "Filtro de ar do motor", "84213100", 52, 20, 150),
    ("Filtros", "Filtro de combustivel", "84212300", 44, 20, 120),
    ("Filtros", "Filtro de ar condicionado", "84213990", 41, 20, 120),
    ("Eletrica", "Bateria 60Ah", "85071000", 510, 3, 20),
    ("Eletrica", "Vela de ignicao", "85111000", 48, 40, 240),
    ("Eletrica", "Alternador", "85115000", 780, 1, 6),
    ("Eletrica", "Motor de partida", "85114000", 690, 1, 6),
    ("Eletrica", "Bobina de ignicao", "85113000", 160, 4, 24),
    ("Pneus", "Pneu aro 14", "40111000", 360, 4, 28),
    ("Pneus", "Pneu aro 15", "40111000", 425, 4, 32),
    ("Pneus", "Pneu aro 16", "40111000", 520, 4, 24),
    ("Lubrificantes", "Oleo 5W30 sintetico 1L", "27101932", 45, 60, 400),
    ("Lubrificantes", "Oleo 15W40 mineral 1L", "27101932", 29, 60, 400),
    ("Lubrificantes", "Aditivo para radiador 1L", "38200000", 24, 24, 160),
    ("Lubrificantes", "Graxa multiuso 500g", "34031900", 32, 12, 80),
    ("Motor", "Correia dentada", "40103900", 150, 4, 30),
    ("Motor", "Correia do alternador", "40103900", 55, 6, 40),
    ("Motor", "Kit de embreagem", "87089300", 640, 1, 8),
    ("Motor", "Junta do cabecote", "84841000", 190, 2, 12),
    ("Motor", "Bomba de agua", "84137010", 175, 2, 16),
    ("Motor", "Bomba de combustivel", "84133030", 290, 2, 12),
    ("Iluminacao", "Lampada de farol H4", "85392190", 35, 40, 300),
    ("Iluminacao", "Lanterna traseira", "85122021", 210, 2, 16),
    ("Iluminacao", "Farol dianteiro", "85122011", 480, 1, 10),
    ("Acessorios", "Palheta de limpador de para-brisa", "85124000", 38, 20, 160),
    ("Acessorios", "Kit de tapetes automotivos", "87082999", 120, 4, 30),
]

# Reajustes de preço: produto -> (mês a partir do início do período, fator)
CHOQUES = {
    "Bateria 60Ah": (3, 1.07),
    "Pneu aro 14": (6, 1.09),
    "Pneu aro 15": (6, 1.09),
    "Pneu aro 16": (6, 1.09),
    "Oleo 5W30 sintetico 1L": (9, 1.10),
}

# Sazonalidade: movimento de compras em cada mês do ano
FATOR_MES = {1: 0.85, 2: 0.80, 3: 1.00, 4: 0.95, 5: 1.05, 6: 1.00,
             7: 0.95, 8: 1.00, 9: 1.05, 10: 1.10, 11: 1.20, 12: 1.30}


def centavos(valor):
    """Arredonda para 2 casas decimais, como em valores monetários."""
    return Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def dv_cnpj(base12):
    """Calcula os 2 dígitos verificadores de um CNPJ (12 primeiros dígitos)."""
    pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    pesos2 = [6] + pesos1
    digitos = [int(c) for c in base12]
    for pesos in (pesos1, pesos2):
        soma = sum(d * p for d, p in zip(digitos, pesos))
        resto = soma % 11
        digitos.append(0 if resto < 2 else 11 - resto)
    return digitos[12], digitos[13]


def cnpj_ficticio(rng):
    """CNPJ de 14 dígitos com o último dígito verificador ERRADO de propósito."""
    base = "".join(str(rng.randint(0, 9)) for _ in range(12))
    d1, d2 = dv_cnpj(base)
    return f"{base}{d1}{(d2 + 1) % 10}"


def dv_chave(chave43):
    """Dígito verificador (módulo 11) da chave de acesso de 43 dígitos."""
    soma, peso = 0, 2
    for c in reversed(chave43):
        soma += int(c) * peso
        peso = 2 if peso == 9 else peso + 1
    resto = soma % 11
    return "0" if resto < 2 else str(11 - resto)


def no(pai, tag, texto=None, **atributos):
    """Cria um elemento XML dentro do namespace da NF-e."""
    elemento = ET.SubElement(pai, f"{{{NS}}}{tag}", {k: str(v) for k, v in atributos.items()})
    if texto is not None:
        elemento.text = str(texto)
    return elemento


def meses_desde(inicio, dia):
    """Quantos meses se passaram desde o mês de início (0 = mesmo mês)."""
    return (dia.year - inicio.year) * 12 + dia.month - inicio.month


def indices_de_preco(rng, n_meses):
    """Série mensal de preço de cada produto: tendência + oscilação + reajustes."""
    indices = {}
    for _, desc, *_ in PRODUTOS:
        deriva = rng.uniform(-0.02, 0.14) / 12   # variação anual entre -2% e +14%
        valor, serie = 1.0, []
        for m in range(n_meses):
            valor *= 1 + rng.gauss(deriva, 0.012)
            fator = 1.0
            if desc in CHOQUES and m >= CHOQUES[desc][0]:
                fator = CHOQUES[desc][1]
            serie.append(valor * fator)
        indices[desc] = serie
    return indices


def sortear_itens(rng, forn, offset, indices):
    """Escolhe os produtos da nota entre as categorias que o fornecedor vende."""
    candidatos = [p for p in PRODUTOS if p[0] in forn["cats"]]
    k = min(len(candidatos), rng.choice([1, 1, 2, 2, 3, 3, 4, 5, 6]))
    itens = []
    for n, prod in enumerate(rng.sample(candidatos, k), start=1):
        cat, desc, ncm, base, qmin, qmax = prod
        qtd = rng.randint(qmin, qmax)
        preco = centavos(base * forn["markup"] * indices[desc][offset] * rng.gauss(1, 0.015))
        itens.append({"n": n, "cod": f"{SIGLA[cat]}-{PRODUTOS.index(prod) + 1:03d}", "desc": desc,
                      "ncm": ncm, "qtd": qtd, "preco": preco, "total": centavos(qtd * preco)})
    return itens


def montar_nfe(rng, forn, dest, numero, momento, itens):
    """Monta uma NF-e completa e devolve (chave, árvore XML, valor total)."""
    nome_dest, uf_dest, mun_dest, cnpj_dest = dest

    # --- totais ---
    v_prod = sum(i["total"] for i in itens)
    v_desc = centavos(v_prod * Decimal(rng.randint(2, 6)) / 100) if rng.random() < 0.25 else Decimal("0.00")
    v_frete = centavos(rng.uniform(20, 180)) if rng.random() < 0.35 else Decimal("0.00")
    v_nf = v_prod - v_desc + v_frete

    # --- duplicatas (parcelas a pagar) ---
    prazos = forn["prazos"]
    parcela = centavos(v_nf / len(prazos))
    valores = [parcela] * (len(prazos) - 1) + [v_nf - parcela * (len(prazos) - 1)]

    # --- chave de acesso (44 dígitos) ---
    c_nf = f"{rng.randint(0, 99999999):08d}"
    base43 = (CODIGO_UF[forn["uf"]] + momento.strftime("%y%m") + forn["cnpj"] +
              "55" + "001" + f"{numero:09d}" + "1" + c_nf)
    chave = base43 + dv_chave(base43)

    # --- documento XML ---
    proc = ET.Element(f"{{{NS}}}nfeProc", {"versao": "4.00"})
    nfe = no(proc, "NFe")
    inf = no(nfe, "infNFe", Id=f"NFe{chave}", versao="4.00")

    ide = no(inf, "ide")
    no(ide, "cUF", CODIGO_UF[forn["uf"]])
    no(ide, "cNF", c_nf)
    no(ide, "natOp", "Venda de mercadoria")
    no(ide, "mod", "55")
    no(ide, "serie", "1")
    no(ide, "nNF", numero)
    no(ide, "dhEmi", momento.isoformat(timespec="seconds"))
    no(ide, "tpNF", "1")
    no(ide, "tpAmb", "2")  # 2 = homologação (ambiente de teste)

    emi = no(inf, "emit")
    no(emi, "CNPJ", forn["cnpj"])
    no(emi, "xNome", forn["nome"])
    end_e = no(emi, "enderEmit")
    no(end_e, "xMun", forn["mun"])
    no(end_e, "UF", forn["uf"])

    des = no(inf, "dest")
    no(des, "CNPJ", cnpj_dest)
    no(des, "xNome", nome_dest)
    end_d = no(des, "enderDest")
    no(end_d, "xMun", mun_dest)
    no(end_d, "UF", uf_dest)

    cfop = "5102" if forn["uf"] == uf_dest else "6102"
    for i in itens:
        det = no(inf, "det", nItem=i["n"])
        prod = no(det, "prod")
        no(prod, "cProd", i["cod"])
        no(prod, "xProd", i["desc"])
        no(prod, "NCM", i["ncm"])
        no(prod, "CFOP", cfop)
        no(prod, "uCom", "UN")
        no(prod, "qCom", f"{i['qtd']:.4f}")
        no(prod, "vUnCom", f"{i['preco']:.2f}")
        no(prod, "vProd", f"{i['total']:.2f}")

    tot = no(inf, "total")
    icms = no(tot, "ICMSTot")
    no(icms, "vProd", f"{v_prod:.2f}")
    no(icms, "vFrete", f"{v_frete:.2f}")
    no(icms, "vDesc", f"{v_desc:.2f}")
    no(icms, "vNF", f"{v_nf:.2f}")

    transp = no(inf, "transp")
    no(transp, "modFrete", "0" if v_frete > 0 else "9")

    cobr = no(inf, "cobr")
    fat = no(cobr, "fat")
    no(fat, "nFat", f"{numero:09d}")
    no(fat, "vOrig", f"{v_nf:.2f}")
    no(fat, "vDesc", "0.00")
    no(fat, "vLiq", f"{v_nf:.2f}")
    for n, (dias, valor) in enumerate(zip(prazos, valores), start=1):
        dup = no(cobr, "dup")
        no(dup, "nDup", f"{n:03d}")
        no(dup, "dVenc", (momento.date() + timedelta(days=dias)).isoformat())
        no(dup, "vDup", f"{valor:.2f}")

    pag = no(inf, "pag")
    det_pag = no(pag, "detPag")
    no(det_pag, "indPag", "1")   # 1 = pagamento a prazo
    no(det_pag, "tPag", "15")    # 15 = boleto bancário
    no(det_pag, "vPag", f"{v_nf:.2f}")

    adic = no(inf, "infAdic")
    no(adic, "infCpl", "DOCUMENTO FICTICIO - PROJETO DE PORTFOLIO - SEM VALOR FISCAL")

    prot = no(proc, "protNFe", versao="4.00")
    ip = no(prot, "infProt")
    no(ip, "tpAmb", "2")
    no(ip, "chNFe", chave)
    no(ip, "dhRecbto", (momento + timedelta(seconds=rng.randint(1, 20))).isoformat(timespec="seconds"))
    no(ip, "nProt", "9" + f"{rng.randint(0, 10**14 - 1):014d}")
    no(ip, "cStat", "100")
    no(ip, "xMotivo", "Autorizado o uso da NF-e")

    return chave, ET.ElementTree(proc), v_nf


def notas_do_dia(rng, dia, por_dia):
    """Quantas notas gerar em cada dia: sazonalidade por mês e menos no fim de semana."""
    media = por_dia * FATOR_MES[dia.month]
    if dia.weekday() == 6:      # domingo
        return rng.randint(0, 1)
    if dia.weekday() == 5:      # sábado
        return rng.randint(0, max(1, round(media / 3)))
    return rng.randint(max(1, round(media * 0.6)), max(2, round(media * 1.4)))


def data_iso(texto):
    return date.fromisoformat(texto)


def main():
    hoje = date.today()
    ap = argparse.ArgumentParser(description="Gera NF-e fictícias em XML (empresa compradora de autopeças).")
    ap.add_argument("--inicio", type=data_iso, default=date(hoje.year, 1, 1), help="data inicial AAAA-MM-DD (padrão: 1º de janeiro do ano atual)")
    ap.add_argument("--fim", type=data_iso, default=hoje, help="data final AAAA-MM-DD (padrão: hoje)")
    ap.add_argument("--por-dia", type=int, default=12, help="média de notas em dia útil (antes da sazonalidade)")
    ap.add_argument("--semente", type=int, default=42, help="número que torna o resultado repetível")
    ap.add_argument("--saida", default="data/xml_origem", help="pasta de saída dos XMLs")
    ap.add_argument("--limpar", action="store_true", help="apaga os XMLs antigos da pasta antes de gerar")
    args = ap.parse_args()
    if args.fim < args.inicio:
        ap.error("--fim não pode ser anterior a --inicio")

    rng = random.Random(args.semente)
    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)
    if args.limpar:
        for antigo in saida.glob("*.xml"):
            antigo.unlink()

    fornecedores = []
    for nome, uf, mun, cats, peso, prazos, markup in FORNECEDORES:
        fornecedores.append({"nome": nome, "uf": uf, "mun": mun, "cats": cats, "peso": peso,
                             "prazos": prazos, "markup": markup, "cnpj": cnpj_ficticio(rng),
                             "numero": rng.randint(100, 5000)})
    destinatario = (*DESTINATARIO, cnpj_ficticio(rng))
    pesos = [f["peso"] for f in fornecedores]
    n_meses = meses_desde(args.inicio, args.fim) + 1
    indices = indices_de_preco(rng, n_meses)

    ET.register_namespace("", NS)
    total, valor_total = 0, Decimal("0")
    por_mes, por_fornecedor = {}, {}

    dia = args.inicio
    while dia <= args.fim:
        for _ in range(notas_do_dia(rng, dia, args.por_dia)):
            forn = rng.choices(fornecedores, weights=pesos)[0]
            forn["numero"] += 1
            momento = datetime.combine(
                dia, time(rng.randint(8, 18), rng.randint(0, 59), rng.randint(0, 59)), tzinfo=FUSO)
            itens = sortear_itens(rng, forn, meses_desde(args.inicio, dia), indices)
            chave, arvore, v_nf = montar_nfe(rng, forn, destinatario, forn["numero"], momento, itens)
            ET.indent(arvore, space="  ")
            arvore.write(saida / f"{chave}.xml", encoding="utf-8", xml_declaration=True)
            total += 1
            valor_total += v_nf
            chave_mes = (dia.year, dia.month)
            n, v = por_mes.get(chave_mes, (0, Decimal("0")))
            por_mes[chave_mes] = (n + 1, v + v_nf)
            por_fornecedor[forn["nome"]] = por_fornecedor.get(forn["nome"], Decimal("0")) + v_nf
        dia += timedelta(days=1)

    print(f"{total} NF-e fictícias geradas em '{saida}' ({args.inicio:%d/%m/%Y} a {args.fim:%d/%m/%Y}, semente {args.semente}).")
    print(f"Valor total das notas: R$ {valor_total:,.2f}")
    print("\nNotas por mês:")
    for (ano, mes), (n, v) in sorted(por_mes.items()):
        print(f"  {mes:02d}/{ano}: {n:4d} notas   R$ {v:>14,.2f}")
    print("\nMaiores fornecedores (valor):")
    for nome, v in sorted(por_fornecedor.items(), key=lambda x: -x[1])[:3]:
        print(f"  {nome}: R$ {v:,.2f} ({v / valor_total:.0%})")


if __name__ == "__main__":
    main()



    