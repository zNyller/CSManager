"""
CS2 Manager – Módulo principal (com Modo Carreira completo)
Novidades:
  - Sistema de Fama/Reputação com tier e benefícios
  - XP e levelup de jogadores (habilidade sobe in-game)
  - Rivalidades dinâmicas com efeitos reais nas partidas
  - Manchetes entre torneios
  - Objetivos elaborados por temporada com recompensas
"""

from __future__ import annotations
from collections import Counter

import random
import sys
import time
from dataclasses import dataclass, field
from typing import Optional

import dados
import save as sv
import career as cr
import constants as const
import utils as util
from systems import match

# ──────────────────────────────────────────────
# DATACLASSES
# ──────────────────────────────────────────────
@dataclass
class Player:
    nome: str
    role: str
    habilidade: int
    preco: int
    estilo: str = ""
    nacionalidade: str = ""


@dataclass
class TournamentResult:
    colocacao: str
    historico: list[tuple[str, bool, str]]
    prize: int
    pontos_hltv: int
    moral_final: int
    mvp_nome: str = ""


@dataclass
class HLTVEntry:
    torneio: str
    tier: int
    fase: str
    pontos_brutos: int
    mes_conquista: int

    def decayed(self, mes_atual: int) -> int:
        meses_passados = mes_atual - self.mes_conquista
        fator = max(0.0, 1.0 - meses_passados / const.HLTV_DECAY_MONTHS)
        return int(self.pontos_brutos * fator)


@dataclass
class GameState:
    time_jogador: list[dict]
    nome_time: str = "Seu time"
    orcamento: int = const.INITIAL_BUDGET
    moral: int = 50
    ranking_pontos: int = 0
    historico_partidas: list[dict] = field(default_factory=list)
    historico_torneios: list[dict] = field(default_factory=list)
    hltv_entries: list[HLTVEntry] = field(default_factory=list)
    mes_atual: int = 1
    temporada_atual: int = 1
    evento_atual: int = 0
    career: cr.CareerState = field(default_factory=cr.CareerState)

    def hltv_score(self) -> int:
        return sum(e.decayed(self.mes_atual) for e in self.hltv_entries)

    def hltv_ranking_label(self) -> str:
        score = self.hltv_score()
        if score >= 900:
            return "#1  🥇 Top 1"
        if score >= 700:
            return "#5  🥈 Top 5"
        if score >= 500:
            return "#10 🥉 Top 10"
        if score >= 300:
            return "#20 Top 20"
        if score >= 150:
            return "#30 Top 30"
        if score >= 50:
            return "~#50"
        return "Fora do ranking"


# ──────────────────────────────────────────────
# LÓGICA DE TIME
# ──────────────────────────────────────────────
def calcular_forca_time(
    time_jogador: list[dict], moral: int = 50, bonus_fama: int = 0
) -> float:
    if len(time_jogador) != const.TEAM_SIZE:
        return 0.0
    
    def calcular_quimica(time_jogador: list[dict]) -> float:
        nacionalidades = [p.get("nacionalidade", "UNK") for p in time_jogador]
        contagem = Counter(nacionalidades)

        bonus = 0

        for pais, qtd in contagem.items():
            if qtd >= 3:
                bonus += (qtd - 2) * 2   # +2 por jogador acima de 2

        # bônus extra se TODOS forem do mesmo país
        if len(contagem) == 1:
            bonus += 2

        return bonus

    media = sum(p["habilidade"] for p in time_jogador) / const.TEAM_SIZE
    tem_awper = any(p["role"] == "AWPer" for p in time_jogador)
    tem_igl = any(p["role"] == "IGL" for p in time_jogador)
    bonus_comp = 2 if (tem_awper and tem_igl) else 0
    roles_unicos = len({p["role"] for p in time_jogador})
    bonus_comp += (roles_unicos - 2) * 3
    bonus_moral = round((moral - 50) / 10, 1)
    bonus_fama_val = round(bonus_fama / 20, 1)  # até +5 no topo
    bonus_quimica = calcular_quimica(time_jogador)

    return round(media + bonus_comp + bonus_moral + bonus_fama_val + bonus_quimica, 1)


def ajustar_moral(moral_atual: int, venceu: bool) -> int:
    delta = random.randint(5, 12) if venceu else -random.randint(5, 10)
    return max(0, min(100, moral_atual + delta))


def descricao_moral(moral: int) -> str:
    thresholds = [
        (80, "🔥 IMBATÍVEL"),
        (60, "😎 Confiante"),
        (40, "😐 Estável"),
        (20, "😟 Abalado"),
    ]
    for limite, desc in thresholds:
        if moral >= limite:
            return desc
    return "💀 Em crise"

# ──────────────────────────────────────────────
# EVENTOS ENTRE PARTIDAS
# ──────────────────────────────────────────────
_EVENTOS = {
    "entrevista": (
        "🎤 Entrevista no palco! Jogadores aparecem confiantes.",
        "   → Pequeno boost de performance.",
        {"tipo": "moral", "valor": 0.05},
        5,
    ),
    "cansaco": (
        "😴 Sequência pesada de jogos... time chegou cansado.",
        "   → Performance levemente reduzida.",
        {"tipo": "moral", "valor": -0.05},
        -5,
    ),
    "torcida": (
        "🔥 A torcida está INSANA com seu time!",
        "   → Maior chance de clutch!",
        {"tipo": "clutch_boost", "valor": 0.10},
        8,
    ),
    "pressao": (
        "😰 Jogo decisivo... pressão absurda no server.",
        "   → Chance de erro aumentada.",
        {"tipo": "pressao", "valor": -0.08},
        -8,
    ),
    "treino": (
        "💪 Time fez sessão extra de treino ontem.",
        "   → Coordenação de time melhorada!",
        {"tipo": "moral", "valor": 0.07},
        6,
    ),
    "polemica": (
        "📱 Polêmica nas redes envolvendo um jogador.",
        "   → Concentração prejudicada.",
        {"tipo": "pressao", "valor": -0.06},
        -10,
    ),
}


def evento_entre_partidas(moral_atual: int) -> tuple[dict, int]:
    print("\n🎭 MOMENTO ENTRE PARTIDAS...")
    time.sleep(1.2)
    chave = random.choice(list(_EVENTOS))
    linha1, linha2, bonus, delta = _EVENTOS[chave]
    util.digitar(linha1)
    util.digitar(linha2)
    return bonus, delta


# ──────────────────────────────────────────────
# SISTEMA HLTV
# ──────────────────────────────────────────────
def calcular_pontos_hltv(fase: str, tier: int) -> int:
    base = const.HLTV_BASE_POINTS.get(fase, 50)
    mult = const.HLTV_TIER_MULTIPLIER.get(tier, 0.4)
    return int(base * mult)


def exibir_ranking_hltv(state: GameState) -> None:
    util.separador()
    print("📊 RANKING HLTV — HISTÓRICO DE PONTOS")
    util.separador("-")
    print(
        f"{'Torneio':<22} {'Tier':<6} {'Fase':<28} {'Pts brutos':>10} {'Pts atuais':>10}"
    )
    util.separador("-")
    total = 0
    for e in state.hltv_entries:
        atual = e.decayed(state.mes_atual)
        total += atual
        tier_str = f"S{e.tier}" if e.tier == 1 else f"T{e.tier}"
        print(
            f"{e.torneio:<22} {tier_str:<6} {e.fase:<28} "
            f"{e.pontos_brutos:>10,} {atual:>10,}"
        )
    util.separador("-")
    print(f"{'TOTAL HLTV (com decay)':>56} {total:>10,}")
    print(f"\n🌍 Posição estimada: {state.hltv_ranking_label()}")
    util.separador()


# ──────────────────────────────────────────────
# TORNEIO COMPLETO
# ──────────────────────────────────────────────
def simulate_tournament(
    time_jogador: list[dict], torneio: dict, moral: int, state: GameState
) -> TournamentResult:
    tier = torneio.get("tier", 2)
    nome_time = state.nome_time
    print(f"\n🏆 ENTRANDO NO {torneio['nome'].upper()}!")
    print(f"   Formato: {torneio['descricao']}")
    print(f"   Prize Pool: {torneio['prize_pool']}")
    print(f"   Tier: {'S-Tier' if tier == 1 else f'Tier {tier}'}")

    if state.career.fama >= 60:
        print(
            f"\n   🌟 Fama alta ({state.career.fama}) — acesso direto garantido como wildcard!"
        )
    util.separador()

    vitorias = derrotas = 0
    historico: list[tuple[str, bool, str]] = []
    vitorias_necessarias = torneio["vitorias_para_playoffs"]
    ultimo_oponente = None
    mvp_torneio = ""

    print(f"\n📍 FASE INICIAL — {torneio['formato'].upper()}")

    rodada = 1
    while vitorias < vitorias_necessarias and derrotas < 3:
        print(f"\nRodada {rodada} da fase inicial...")
        bonus_evento, delta_moral = evento_entre_partidas(moral)
        moral = max(0, min(100, moral + delta_moral))

        oponentes_possiveis = [
            t for t in dados.REAL_TEAMS if t != ultimo_oponente
        ]
        oponente = random.choice(oponentes_possiveis)
        ultimo_oponente = oponente

        res = match.simular_partida(
            time_jogador,
            oponente,
            bo3=True,
            bonus_evento=bonus_evento,
            moral=moral,
            nome_time=nome_time,
            coach_calls=False,
            career_state=state.career,
            fama=state.career.fama,
        )
        historico.append((oponente["nome"], res.venceu, res.placar))
        mvp_torneio = res.mvp

        if res.venceu:
            vitorias += 1
            moral = ajustar_moral(moral, True)
            util.digitar(
                f"✅ Vitória! ({vitorias}W - {derrotas}L) | "
                f"Moral: {descricao_moral(moral)}"
            )
        else:
            derrotas += 1
            moral = ajustar_moral(moral, False)
            util.digitar(
                f"❌ Derrota! ({vitorias}W - {derrotas}L) | "
                f"Moral: {descricao_moral(moral)}"
            )
        rodada += 1

    if vitorias < vitorias_necessarias:
        fase = "Eliminado na fase inicial"
        prize = dados.PRIZE_MONEY.get(fase, 5_000)
        pontos = calcular_pontos_hltv(fase, tier)
        util.digitar(f"\n😔 ELIMINADO NA FASE INICIAL. É DURO TIGRÃO...")
        util.digitar(f"   💰 Prize money: ${prize:,}   |   📊 +{pontos} pts HLTV")
        _registrar_hltv(state, torneio["nome"], tier, fase, pontos)
        return TournamentResult(fase, historico, prize, pontos, moral, mvp_torneio)

    util.digitar("\n🎟️  CLASSIFICADO PARA OS PLAYOFFS!")
    util.digitar("\n🔥 PLAYOFFS — SINGLE ELIMINATION (BO3)")
    fases_playoff = ["Quartas de Final", "Semifinal", "FINAL"]
    oponentes_playoffs = sorted(
        dados.REAL_TEAMS, key=lambda x: x["forca"], reverse=True
    )[:6]

    for fase in fases_playoff:
        oponente = random.choice(oponentes_playoffs)
        util.digitar(f"\n📍 {fase} contra {oponente['nome']}")

        bonus_evento, delta_moral = evento_entre_partidas(moral)
        moral = max(0, min(100, moral + delta_moral))

        res = match.simular_partida(
            time_jogador,
            oponente,
            bo3=True,
            bonus_evento=bonus_evento,
            moral=moral,
            nome_time=nome_time,
            coach_calls=True,
            career_state=state.career,
            fama=state.career.fama,
        )
        historico.append((oponente["nome"], res.venceu, res.placar))
        mvp_torneio = res.mvp

        if not res.venceu:
            moral = ajustar_moral(moral, False)
            chave = f"Eliminado na fase {fase}."
            prize = dados.PRIZE_MONEY.get(chave, 25_000)
            pontos = calcular_pontos_hltv(fase, tier)
            util.digitar(f"\n🏅 Eliminado na fase {fase}. É DURO TIGRÃO...")
            util.digitar(f"   💰 Prize money: ${prize:,}   |   📊 +{pontos} pts HLTV")
            _registrar_hltv(state, torneio["nome"], tier, fase, pontos)
            return TournamentResult(chave, historico, prize, pontos, moral, mvp_torneio)

        moral = ajustar_moral(moral, True)
        util.digitar(f"🏆 Avançando! | Moral: {descricao_moral(moral)}")

    prize = dados.PRIZE_MONEY.get("CAMPEÃO", 100_000)
    pontos = calcular_pontos_hltv("CAMPEÃO", tier)
    util.digitar("\n🎉🎉🎉 CAMPEÃO DO TORNEIO!!! 🏆🎉🎉🎉")
    util.digitar(f"   💰 Prize money: ${prize:,}   |   📊 +{pontos} pts HLTV")
    _registrar_hltv(state, torneio["nome"], tier, "CAMPEÃO", pontos)
    return TournamentResult("CAMPEÃO", historico, prize, pontos, moral, mvp_torneio)


def _registrar_hltv(
    state: GameState, torneio: str, tier: int, fase: str, pontos: int
) -> None:
    entry = HLTVEntry(
        torneio=torneio,
        tier=tier,
        fase=fase,
        pontos_brutos=pontos,
        mes_conquista=state.mes_atual,
    )
    state.hltv_entries.append(entry)
    state.ranking_pontos = state.hltv_score()
    state.mes_atual += 2


# ──────────────────────────────────────────────
# MERCADO DE TRANSFERÊNCIAS (com desconto de fama)
# ──────────────────────────────────────────────
def mostrar_transferencias(
    jogadores_disponiveis: list[dict], desconto: float = 0.0
) -> None:
    label_desc = (
        f"  (Fama: -{int(desconto*100)}% de desconto)" if desconto else ""
    )
    print(f"\n📋 LISTA DE TRANSFERÊNCIAS{label_desc}")
    util.separador("-", 90)
    print(
        f"{'#':>3}  {'Nome':<12} {'Role':<9} {'Hab':>4}  {'Nível':>6}  {'Preço':>12}"
    )
    util.separador("-", 90)
    for i, p in enumerate(jogadores_disponiveis, 1):
        preco_final = int(p["preco"] * (1.0 - desconto))
        nivel_str = f"Lv{p.get('nivel', 1)}"
        print(
            f"{i:3d}. {p['nome']:<12} {p['role']:<9} {p['habilidade']:>4}  "
            f"{nivel_str:>6}  ${preco_final // 1_000_000:>4}M"
        )
    util.separador("-", 90)


def mercado_transferencias(
    state: GameState, jogadores_disponiveis: list[dict]
) -> list[dict]:
    desconto = state.career.desconto_contratacao()
    _MENU = {
        "1": "Vender jogador",
        "2": "Comprar jogador",
        "3": "Ver meu time",
        "4": "Sair",
    }

    while True:
        util.separador()
        print("💼 MERCADO DE TRANSFERÊNCIAS")
        if desconto:
            print(f"   🌟 Bônus de fama: {int(desconto*100)}% de desconto!")
        util.separador()
        for k, v in _MENU.items():
            print(f"{k}. {v}")
        op = input("Escolha: ").strip()

        if op == "1":
            print("\nSeu time atual:")
            for i, p in enumerate(state.time_jogador):
                valor_venda = int(p["preco"] * const.SELL_DISCOUNT)
                c = state.career.garantir_career(p["nome"])
                print(
                    f"{i+1}. {p['nome']:12} ({p['role']}) Lv{c.nivel} "
                    f"— Venda: ${valor_venda // 1_000_000:.1f}M"
                )
            try:
                idx = int(input("Quem vender? (0 = cancelar): ")) - 1
                if idx < 0:
                    continue
                vendido = state.time_jogador.pop(idx)
                recebe = int(vendido["preco"] * const.SELL_DISCOUNT)
                state.orcamento += recebe
                jogadores_disponiveis.append(vendido)
                print(
                    f"✅ {vendido['nome']} vendido por ${recebe // 1_000_000:.1f}M"
                )
            except (ValueError, IndexError):
                print("❌ Entrada inválida.")

        elif op == "2":
            if len(state.time_jogador) >= const.TEAM_SIZE:
                print("❌ Time cheio! Venda alguém primeiro.")
                continue
            mostrar_transferencias(jogadores_disponiveis, desconto)
            try:
                idx = int(input("Número do jogador (0 = cancelar): ")) - 1
                if idx < 0:
                    continue
                jogador = jogadores_disponiveis[idx]
                preco_final = int(jogador["preco"] * (1.0 - desconto))
                if preco_final > state.orcamento:
                    print(
                        f"❌ Sem grana! Precisa de "
                        f"${preco_final // 1_000_000}M, "
                        f"você tem {util.formatar_dinheiro(state.orcamento)}"
                    )
                    continue
                state.time_jogador.append(jogador)
                state.orcamento -= preco_final
                jogadores_disponiveis.pop(idx)
                print(f"✅ {jogador['nome']} contratado!")
                print(f"💰 Restante: {util.formatar_dinheiro(state.orcamento)}")
            except (ValueError, IndexError):
                print("❌ Entrada inválida.")

        elif op == "3":
            print("\nSeu time:")
            for p in state.time_jogador:
                c = state.career.garantir_career(p["nome"])
                print(
                    f"  • {p['nome']:12} ({p['role']:8}) "
                    f"Hab:{p['habilidade']} Lv{c.nivel} XP:{c.xp}/{c.xp_para_proximo()}"
                )
            print(f"Tamanho: {len(state.time_jogador)}/{const.TEAM_SIZE}")
            print(f"💰 Orçamento: {util.formatar_dinheiro(state.orcamento)}")

        elif op == "4":
            if len(state.time_jogador) != const.TEAM_SIZE:
                print(
                    f"⚠️  Time incompleto ({len(state.time_jogador)}/{const.TEAM_SIZE})."
                )
                continue
            break
        else:
            print("❌ Opção inválida.")

    return jogadores_disponiveis


# ──────────────────────────────────────────────
# MONTAGEM E EXIBIÇÃO DO TIME
# ──────────────────────────────────────────────
def _montar_time(
    state: GameState, jogadores_disponiveis: list[dict]
) -> list[dict]:
    print("\n🔥 FASE 1 — MONTE SEU TIME (5 contratações)")
    while len(state.time_jogador) < const.TEAM_SIZE:
        mostrar_transferencias(jogadores_disponiveis)
        vagas = const.TEAM_SIZE - len(state.time_jogador)
        print(
            f"\n💰 Orçamento: {util.formatar_dinheiro(state.orcamento)}  |  Vagas: {vagas}"
        )
        try:
            escolha = input(
                f"Jogador #{len(state.time_jogador)+1} "
                f"(número ou 0 = ver orçamento): "
            ).strip()
            if escolha == "0":
                print(f"💰 Restante: {util.formatar_dinheiro(state.orcamento)}")
                continue
            idx = int(escolha) - 1
            if not (0 <= idx < len(jogadores_disponiveis)):
                print("❌ Número inválido!")
                continue
            jogador = jogadores_disponiveis[idx]
            if jogador["preco"] > state.orcamento:
                print(
                    f"❌ Sem grana! Custa ${jogador['preco'] // 1_000_000}M."
                )
                continue
            state.time_jogador.append(jogador)
            state.orcamento -= jogador["preco"]
            jogadores_disponiveis.pop(idx)
            print(f"✅ {jogador['nome']} ({jogador['role']}) contratado!")
            print(f"💰 Restante: {util.formatar_dinheiro(state.orcamento)}")
            time.sleep(1.5)
        except ValueError:
            print("❌ Digite um número válido!")
    return jogadores_disponiveis


def _exibir_time(state: GameState) -> None:
    forca = calcular_forca_time(
        state.time_jogador, state.moral, state.career.fama
    )
    util.separador("=", 70)
    print("🏟️  TIME MONTADO!")
    print(f"{'Nome':<14} {'Role':<9} {'Hab':>4}  {'Nív':>4}  {'Preço':>8}")
    util.separador("-", 45)
    for p in state.time_jogador:
        c = state.career.garantir_career(p["nome"])
        print(
            f"{p['nome']:<14} {p['role']:<9} {p['habilidade']:>4}  "
            f"Lv{c.nivel:<3}  ${p['preco'] // 1_000_000}M"
        )
    print(f"\n⚡ Força: {forca}")
    print(f"🧠 Moral: {descricao_moral(state.moral)} ({state.moral}/100)")
    print(f"🌟 Fama : {state.career.fama} — {state.career.tier_fama()}")
    util.separador("=", 70)


# ──────────────────────────────────────────────
# MENUS
# ──────────────────────────────────────────────
def _exibir_menu_principal(state: GameState) -> None:
    util.separador()
    print(
        f"  {state.nome_time.upper()} — T{state.temporada_atual} "
        f"| Evento {state.evento_atual}/{const.EVENTOS_POR_TEMPORADA}"
    )
    util.separador("-", 60)
    print(f"  💰 Orçamento : {util.formatar_dinheiro(state.orcamento)}")
    print(f"  🧠 Moral     : {descricao_moral(state.moral)} ({state.moral}/100)")
    print(f"  📊 HLTV      : {state.hltv_score()} pts  ({state.hltv_ranking_label()})")
    print(f"  🌟 Fama      : {state.career.fama}/100 — {state.career.tier_fama()}")
    print(
        f"  ⚡ Força      : {calcular_forca_time(state.time_jogador, state.moral, state.career.fama)}"
    )
    util.separador()
    print("1. Partida amistosa")
    print("2. Próximo evento da temporada  ◄")
    print("3. Mercado de transferências")
    print("4. Ver estatísticas do time")
    print("5. Calendário da temporada")
    print("7. Ranking HLTV detalhado")
    print("8. Manchetes recentes")
    print("0. Salvar e sair")


# ──────────────────────────────────────────────
# SISTEMA DE TEMPORADA
# ──────────────────────────────────────────────
CALENDARIO_TEMPORADA: list[tuple[int, str, int]] = [
    (1, "ESL Pro League", 2),
    (3, "BLAST Premier Spring", 1),
    (5, "IEM Cologne", 1),
    (7, "ESL One Cologne", 2),
    (9, "BLAST Premier Fall", 1),
    (11, "CS2 World Championship", 1),
]


def exibir_calendario_temporada(state: GameState) -> None:
    util.separador("=", 62)
    print(f"  📅 TEMPORADA {state.temporada_atual} — CALENDÁRIO")
    util.separador("-", 62)

    metas = cr.gerar_objetivos_temporada(state.temporada_atual, state.career)
    prize_acumulado = sum(
        h["prize"]
        for h in state.historico_torneios
        if h.get("temporada") == state.temporada_atual
    )
    hltv_atual = state.hltv_score()

    print(f"  📊 HLTV atual: {hltv_atual} pts")
    print(f"  💰 Prize da temporada: {util.formatar_dinheiro(prize_acumulado)}")
    print(f"  🌟 Fama: {state.career.fama}/100 ({state.career.tier_fama()})")
    util.separador("-", 62)
    print(f"  {'Mês':<5} {'Evento':<30} {'Tier':<8} {'Status'}")
    util.separador("-", 62)

    for i, (mes, nome, tier) in enumerate(CALENDARIO_TEMPORADA):
        tier_str = "S-Tier" if tier == 1 else f"Tier {tier}"
        if i < state.evento_atual:
            res_hist = [
                h
                for h in state.historico_torneios
                if h.get("temporada") == state.temporada_atual
                and h.get("slot") == i
            ]
            status = (
                f"✅ {res_hist[0]['colocacao']}" if res_hist else "✅ Disputado"
            )
        elif i == state.evento_atual:
            status = "▶️  PRÓXIMO"
        else:
            status = "⬜ Pendente"

        mes_nome = [
            "Jan",
            "Fev",
            "Mar",
            "Abr",
            "Mai",
            "Jun",
            "Jul",
            "Ago",
            "Set",
            "Out",
            "Nov",
            "Dez",
        ][mes - 1]
        print(f"  {mes_nome:<5} {nome:<30} {tier_str:<8} {status}")

    util.separador("=", 62)


def _metas_legado(temporada: int) -> dict:
    if temporada == 1:
        return {"hltv_min": 100, "prize_min": 50_000}
    elif temporada == 2:
        return {"hltv_min": 300, "prize_min": 150_000}
    elif temporada == 3:
        return {"hltv_min": 500, "prize_min": 300_000}
    else:
        return {"hltv_min": 700, "prize_min": 500_000}


def _avaliar_temporada(state: GameState) -> None:
    metas = _metas_legado(state.temporada_atual)
    prize_acumulado = sum(
        h["prize"]
        for h in state.historico_torneios
        if h.get("temporada") == state.temporada_atual
    )
    hltv_atual = state.hltv_score()

    util.separador("=", 62)
    print(f"  🏁 FIM DA TEMPORADA {state.temporada_atual}")
    util.separador("-", 62)
    print(f"  HLTV : {hltv_atual} pts  (meta: {metas['hltv_min']})")
    print(
        f"  Prize: {util.formatar_dinheiro(prize_acumulado)}  "
        f"(meta: {util.formatar_dinheiro(metas['prize_min'])})"
    )
    util.separador("-", 62)

    hltv_ok = hltv_atual >= metas["hltv_min"]
    prize_ok = prize_acumulado >= metas["prize_min"]

    if hltv_ok and prize_ok:
        bonus = 5_000_000
        util.digitar(f"  🏆 METAS CUMPRIDAS! Bônus: +{util.formatar_dinheiro(bonus)}")
        state.orcamento += bonus
        state.moral = min(100, state.moral + 15)
        state.career.ajustar_fama("CAMPEÃO", 2)
    elif hltv_ok or prize_ok:
        util.digitar("  ⚠️  Meta parcialmente cumprida.")
        state.moral = max(0, state.moral - 5)
    else:
        penalidade = 2_000_000
        util.digitar(
            f"  😔 Metas não cumpridas. -{util.formatar_dinheiro(penalidade)}."
        )
        state.orcamento = max(0, state.orcamento - penalidade)
        state.moral = max(0, state.moral - 15)
        state.career.fama = max(0, state.career.fama - 5)

    bonus_moral_fama = state.career.bonus_moral_permanente()
    if bonus_moral_fama:
        state.moral = min(100, state.moral + bonus_moral_fama)
        print(
            f"  👑 Status Lendário: +{bonus_moral_fama} de moral permanente!"
        )

    util.separador("=", 62)
    input("➡️  Pressione ENTER para iniciar a próxima temporada...")

    state.temporada_atual += 1
    state.evento_atual = 0
    state.career.objetivos = cr.gerar_objetivos_temporada(
        state.temporada_atual, state.career
    )
    print(f"\n🎯 Objetivos da Temporada {state.temporada_atual} gerados!")
    for obj in state.career.objetivos:
        print(f"   • {obj.descricao}  🎁 {obj.recompensa_desc}")


def _proximo_evento_temporada(state: GameState) -> Optional[dict]:
    if state.evento_atual >= const.EVENTOS_POR_TEMPORADA:
        return None
    mes, nome, tier = CALENDARIO_TEMPORADA[state.evento_atual]
    torneio_base = next(
        (t for t in dados.TOURNAMENTS if t["nome"] == nome), None
    ) or {
        "nome": nome,
        "descricao": "Circuito oficial CS2",
        "prize_pool": "$500,000" if tier == 1 else "$200,000",
        "formato": "swiss",
        "fases_iniciais": 5,
        "vitorias_para_playoffs": 3,
        "tier": tier,
    }
    torneio_base = dict(torneio_base)
    torneio_base["tier"] = tier
    return torneio_base


# ──────────────────────────────────────────────
# PONTO DE ENTRADA
# ──────────────────────────────────────────────
class Game:
    def __init__(self):
        self.state = None
        self.jogadores_disponiveis = []
        self.save = None

    # ──────────────────────────────────────────────
    # LOOP PRINCIPAL
    # ──────────────────────────────────────────────
    def run(self):
        self._iniciar_jogo()

        input("Pressione qualquer tecla para iniciar sua jornada: ")
        time.sleep(0.4)

        self._configurar_nome_time()
        self._preparar_objetivos()

        print(f"\n💰 Orçamento inicial: {util.formatar_dinheiro(self.state.orcamento)}")

        if len(self.state.time_jogador) < const.TEAM_SIZE:
            self.jogadores_disponiveis = _montar_time(
                self.state, self.jogadores_disponiveis
            )

        _exibir_time(self.state)

        self._loop_principal()

    # ──────────────────────────────────────────────
    # INICIALIZAÇÃO
    # ──────────────────────────────────────────────
    def _iniciar_jogo(self):
        self.save = sv.carregar_jogo()
        self.jogadores_disponiveis = dados.TRANSFER_LIST.copy()

        if self.save:
            print("💾 Save encontrado!")
            escolha = input("Deseja continuar? (s/n): ").lower()

            if escolha == "s":
                self.state = GameState(
                    time_jogador=self.save["time_jogador"],
                    nome_time=self.save.get("nome_time", "Seu time"),
                    orcamento=self.save["orcamento"],
                    moral=self.save["moral"],
                    ranking_pontos=self.save.get("ranking_pontos", 0),
                    historico_partidas=self.save.get("historico_partidas", []),
                    historico_torneios=self.save.get("historico_torneios", []),
                    hltv_entries=[HLTVEntry(**e) for e in self.save.get("hltv_entries", [])],
                    mes_atual=self.save.get("mes_atual", 1),
                    temporada_atual=self.save.get("temporada_atual", 1),
                    evento_atual=self.save.get("evento_atual", 0),
                    career=cr.CareerState.from_dict(self.save.get("career", {})),
                )

                nomes_time = {p["nome"] for p in self.state.time_jogador}
                self.jogadores_disponiveis = [
                    p for p in self.jogadores_disponiveis
                    if p["nome"] not in nomes_time
                ]

                print("✅ Jogo carregado!")
            else:
                sv.deletar_save()
                self.state = GameState(time_jogador=[])
        else:
            self.state = GameState(time_jogador=[])

    def _configurar_nome_time(self):
        if not self.save or self.state.nome_time == "Seu time":
            util.separador()
            print("🏷️  COMO VAI SE CHAMAR SEU TIME?")
            while True:
                nome = input("Nome do time (3-24 caracteres): ").strip()
                if 3 <= len(nome) <= 24:
                    self.state.nome_time = nome
                    print(f"✅ Time registrado: {nome}")
                    break
                print("❌ Nome deve ter entre 3 e 24 caracteres.")
            time.sleep(0.5)

    def _preparar_objetivos(self):
        if not self.state.career.objetivos:
            self.state.career.objetivos = cr.gerar_objetivos_temporada(
                self.state.temporada_atual, self.state.career
            )

    # ──────────────────────────────────────────────
    # LOOP
    # ──────────────────────────────────────────────
    def _loop_principal(self):
        while True:
            _exibir_menu_principal(self.state)
            op = input("\nEscolha (0-9): ").strip()

            if op == "1":
                self._jogar_amistoso()

            elif op == "2":
                self._jogar_evento()

            elif op == "3":
                self.jogadores_disponiveis = mercado_transferencias(
                    self.state, self.jogadores_disponiveis
                )

            elif op == "4":
                self._ver_estatisticas()

            elif op == "5":
                self._ver_historico()

            elif op == "6":
                exibir_calendario_temporada(self.state)

            elif op == "7":
                exibir_ranking_hltv(self.state)

            elif op == "8":
                self._ver_carreira()

            elif op == "9":
                cr.exibir_manchetes(self.state.career)

            elif op == "0":
                self._salvar_e_sair()
                break

            else:
                print("❌ Opção inválida!")

    # ──────────────────────────────────────────────
    # AÇÕES
    # ──────────────────────────────────────────────
    def _jogar_amistoso(self):
        print("\nTimes disponíveis:")
        for i, t in enumerate(dados.REAL_TEAMS):
            e_rival = "⚔️ " if self.state.career.e_rival(t["nome"]) else "   "
            print(f"{i+1:2d}. {e_rival}{t['nome']:<20} (força: {t['forca']})")

        try:
            idx = int(input("Oponente: ")) - 1
            if not (0 <= idx < len(dados.REAL_TEAMS)):
                raise ValueError

            oponente = dados.REAL_TEAMS[idx]

            res = match.simular_partida(
                self.state.time_jogador,
                oponente,
                moral=self.state.moral,
                nome_time=self.state.nome_time,
                coach_calls=False,
                career_state=self.state.career,
                fama=self.state.career.fama,
            )

            self.state.moral = ajustar_moral(self.state.moral, res.venceu)
            self.state.career.registrar_confronto(oponente["nome"], res.venceu)

            for p in self.state.time_jogador:
                kills = res.kills_por_jogador.get(p["nome"], 15)
                _, subiu = self.state.career.registrar_partida_jogador(
                    p,
                    kills // 2,
                    p["nome"] == res.mvp,
                    res.venceu,
                )
                if subiu:
                    print(
                        f"   📈 LEVELUP! {p['nome']} Lv{self.state.career.careers[p['nome']].nivel}!"
                    )

            self.state.historico_partidas.append(
                {
                    "tipo": "Amistoso",
                    "oponente": oponente["nome"],
                    "resultado": "Vitória" if res.venceu else "Derrota",
                    "placar": res.placar,
                }
            )

        except (ValueError, IndexError):
            print("❌ Entrada inválida.")

    def _jogar_evento(self):
        exibir_calendario_temporada(self.state)

        if self.state.evento_atual >= const.EVENTOS_POR_TEMPORADA:
            print("\n⚠️  Todos os eventos da temporada já foram disputados!")
            return

        torneio = _proximo_evento_temporada(self.state)
        if not torneio:
            return

        mes, nome_ev, _ = CALENDARIO_TEMPORADA[self.state.evento_atual]
        mes_nome = [
            "Jan","Fev","Mar","Abr","Mai","Jun",
            "Jul","Ago","Set","Out","Nov","Dez",
        ][mes - 1]

        print(f"\n▶️  {mes_nome} — {nome_ev}")
        confirmacao = input("Participar? (s/n): ").lower()
        if confirmacao != "s":
            return

        slot_atual = self.state.evento_atual
        label_hltv_antes = self.state.hltv_ranking_label()

        resultado = simulate_tournament(
            self.state.time_jogador, torneio, self.state.moral, self.state
        )

        self.state.moral = resultado.moral_final
        self.state.orcamento += resultado.prize

        self.state.historico_torneios.append(
            {
                "torneio": torneio["nome"],
                "colocacao": resultado.colocacao,
                "prize": resultado.prize,
                "pontos": resultado.pontos_hltv,
                "temporada": self.state.temporada_atual,
                "slot": slot_atual,
            }
        )

        self.state.evento_atual += 1

        prize_temp_total = sum(
            h["prize"]
            for h in self.state.historico_torneios
            if h.get("temporada") == self.state.temporada_atual
        )

        delta_fama, bonus_obj = cr.processar_resultado_torneio(
            career=self.state.career,
            nome_time=self.state.nome_time,
            torneio=torneio["nome"],
            tier=torneio.get("tier", 2),
            colocacao=resultado.colocacao,
            historico_partidas=resultado.historico,
            time_jogador=self.state.time_jogador,
            mvp_nome=resultado.mvp_nome,
            hltv_score_atual=self.state.hltv_score(),
            hltv_label_anterior=label_hltv_antes,
            hltv_label_novo=self.state.hltv_ranking_label(),
            prize_temporada_total=prize_temp_total,
            estado_moral=self.state.moral,
        )

        if bonus_obj:
            self.state.orcamento += bonus_obj
            print(f"\n   🎁 Bônus de objetivos: +{util.formatar_dinheiro(bonus_obj)}!")

        sinal_fama = "+" if delta_fama >= 0 else ""

        print(f"\n💰 Orçamento: {util.formatar_dinheiro(self.state.orcamento)}")
        print(f"📊 HLTV: {self.state.hltv_score()} pts  | {self.state.hltv_ranking_label()}")
        print(f"🌟 Fama: {self.state.career.fama}/100 ({sinal_fama}{delta_fama})")

        print("\n📰 MANCHETE:")
        if self.state.career.manchetes:
            util.digitar(f"   {self.state.career.manchetes[0]}")

        if self.state.evento_atual >= const.EVENTOS_POR_TEMPORADA:
            _avaliar_temporada(self.state)

    def _ver_estatisticas(self):
        print(f"\n📊 ESTATÍSTICAS — {self.state.nome_time}")
        forca = calcular_forca_time(
            self.state.time_jogador, self.state.moral, self.state.career.fama
        )
        print(f"Força atual  : {forca}")
        print(f"Moral        : {descricao_moral(self.state.moral)} ({self.state.moral}/100)")
        print(f"Orçamento    : {util.formatar_dinheiro(self.state.orcamento)}")
        print(f"HLTV pts     : {self.state.hltv_score()} ({self.state.hltv_ranking_label()})")
        print(f"Fama         : {self.state.career.fama}/100 — {self.state.career.tier_fama()}")
        print(
            f"Temporada    : {self.state.temporada_atual} | "
            f"Evento: {self.state.evento_atual}/{const.EVENTOS_POR_TEMPORADA}"
        )

        cr.exibir_careers_jogadores(self.state.career, self.state.time_jogador)

        cr.exibir_objetivos(
            self.state.career,
            self.state.hltv_score(),
            sum(
                h["prize"]
                for h in self.state.historico_torneios
                if h.get("temporada") == self.state.temporada_atual
            ),
        )

    def _ver_historico(self):
        print("\n📜 HISTÓRICO")

        if self.state.historico_partidas:
            print("\nAmistosos (últimos 5):")
            for h in self.state.historico_partidas[-5:]:
                print(f"  vs {h['oponente']}: {h['resultado']} ({h['placar']})")

        if self.state.historico_torneios:
            print("\nTorneios:")
            temp_atual = None
            for h in self.state.historico_torneios:
                t = h.get("temporada", "?")
                if t != temp_atual:
                    print(f"\n  — Temporada {t} —")
                    temp_atual = t
                print(
                    f"  {h['torneio']}: {h['colocacao']} | "
                    f"Prize: {util.formatar_dinheiro(h['prize'])} | "
                    f"+{h['pontos']} pts"
                )

    def _ver_carreira(self):
        cr.exibir_fama(self.state.career, self.state.nome_time)
        cr.exibir_rivalidades(self.state.career)
        cr.exibir_careers_jogadores(self.state.career, self.state.time_jogador)

        cr.exibir_objetivos(
            self.state.career,
            self.state.hltv_score(),
            sum(
                h["prize"]
                for h in self.state.historico_torneios
                if h.get("temporada") == self.state.temporada_atual
            ),
        )

    def _salvar_e_sair(self):
        sv.salvar_jogo(
            self.state.time_jogador,
            self.state.orcamento,
            self.state.moral,
            self.state.ranking_pontos,
            self.state.historico_partidas,
            self.state.historico_torneios,
            hltv_entries=[vars(e) for e in self.state.hltv_entries],
            mes_atual=self.state.mes_atual,
            nome_time=self.state.nome_time,
            temporada_atual=self.state.temporada_atual,
            evento_atual=self.state.evento_atual,
            career=self.state.career.to_dict(),
        )
        print("\n👋 Obrigado por jogar! Até a próxima!")


def main():
    game = Game()
    game.run()


if __name__ == "__main__":
    main()