"""Lógica de dimensionamento de um sistema fotovoltaico on-grid (simplificado)."""

import math

# Horas de sol pleno (HSP): kWh/m²/dia, valores médios aproximados.
# Para um projeto real, consulte o CRESESB (cresesb.cepel.br).
CIDADES = {
    "Piracicaba - SP": 5.0,
    "Americana - SP": 5.0,
    "Santa Bárbara d'Oeste - SP": 5.0,
    "Campinas - SP": 5.0,
    "São Paulo - SP": 4.6,
    "Ribeirão Preto - SP": 5.3,
    "Rio de Janeiro - RJ": 5.0,
    "Belo Horizonte - MG": 5.3,
    "Curitiba - PR": 4.3,
    "Florianópolis - SC": 4.5,
    "Porto Alegre - RS": 4.6,
    "Goiânia - GO": 5.4,
    "Brasília - DF": 5.5,
    "Salvador - BA": 5.4,
    "Fortaleza - CE": 5.7,
}

# Custo de disponibilidade (kWh/mês) cobrado mesmo com geração própria.
DISPONIBILIDADE = {"monofasico": 30, "bifasico": 50, "trifasico": 100}

DIAS_MES = 30
TAXA_DESEMPENHO = 0.80  # perdas por temperatura, sujeira, cabos, inversor etc.


def dimensionar(
    consumo_kwh: float,
    cidade: str,
    tarifa: float,
    ligacao: str = "monofasico",
    potencia_painel_wp: float = 550,
    custo_por_kwp: float = 4500,
) -> dict:
    """Calcula o sistema necessário para compensar o consumo informado."""
    if consumo_kwh <= 0:
        raise ValueError("O consumo deve ser maior que zero.")
    if tarifa <= 0:
        raise ValueError("A tarifa deve ser maior que zero.")
    if cidade not in CIDADES:
        raise ValueError("Cidade não encontrada.")
    if ligacao not in DISPONIBILIDADE:
        raise ValueError("Tipo de ligação inválido.")
    if potencia_painel_wp <= 0 or custo_por_kwp <= 0:
        raise ValueError("Potência do painel e custo por kWp devem ser maiores que zero.")

    hsp = CIDADES[cidade]
    disponibilidade = DISPONIBILIDADE[ligacao]
    consumo_a_compensar = max(consumo_kwh - disponibilidade, 0)

    geracao_por_kwp = hsp * DIAS_MES * TAXA_DESEMPENHO  # kWh/mês por kWp instalado
    kwp_necessario = consumo_a_compensar / geracao_por_kwp
    paineis = max(math.ceil(kwp_necessario * 1000 / potencia_painel_wp), 1)

    kwp_instalado = paineis * potencia_painel_wp / 1000
    geracao_mensal = kwp_instalado * geracao_por_kwp
    economia_mensal = min(geracao_mensal, consumo_a_compensar) * tarifa
    investimento = kwp_instalado * custo_por_kwp
    payback_anos = investimento / (economia_mensal * 12) if economia_mensal > 0 else None

    return {
        "cidade": cidade,
        "hsp": hsp,
        "consumo_kwh": round(consumo_kwh, 1),
        "kwp": round(kwp_instalado, 2),
        "paineis": paineis,
        "potencia_painel_wp": potencia_painel_wp,
        "geracao_mensal": round(geracao_mensal),
        "geracao_anual": round(geracao_mensal * 12),
        "economia_mensal": round(economia_mensal, 2),
        "economia_anual": round(economia_mensal * 12, 2),
        "investimento": round(investimento, 2),
        "payback_anos": round(payback_anos, 1) if payback_anos else None,
        "area_m2": round(paineis * 2.6, 1),  # ~2,6 m² por painel de 550 Wp
    }
