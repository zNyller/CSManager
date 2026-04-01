import random
import utils as util
from dataclasses import dataclass, field
from time import sleep
from main import calcular_forca_time, descricao_moral
from typing import Optional
import constants as const
import career as cr
import dados

@dataclass
class MatchResult:
    venceu: bool
    placar: str
    mvp: str
    kills_por_jogador: dict = field(default_factory=dict)

# ──────────────────────────────────────────────
# SIMULAÇÃO DE PARTIDA (BO3) — com rivalidade integrada
# ──────────────────────────────────────────────
def simular_partida(
    time_jogador: list[dict],
    oponente: dict,
    bo3: bool = True,
    bonus_evento: Optional[dict] = None,
    moral: int = 50,
    nome_time: str = "Seu time",
    coach_calls: bool = False,
    career_state: Optional[cr.CareerState] = None,
    fama: int = 0,
) -> MatchResult:

    forca_time = calcular_forca_time(time_jogador, moral, bonus_fama=fama)

    # Modificadores de rivalidade
    rival_prob_bonus = 0
    rival_moral_delta = 0
    if career_state:
        rival_prob_bonus, rival_moral_delta = cr.modificadores_rivalidade(
            career_state, oponente["nome"], moral
        )
        moral = max(0, min(100, moral + rival_moral_delta))

    prob_extra = clutch_bonus = 0.0
    if bonus_evento:
        tipo = bonus_evento["tipo"]
        if tipo in ("moral", "pressao"):
            prob_extra += bonus_evento["valor"]
        elif tipo == "clutch_boost":
            clutch_bonus += bonus_evento["valor"]

    # Star player
    star_player: Optional[dict] = None
    if random.random() < 0.35:
        star_player = random.choice(time_jogador)
        util.digitar(f"\n🌟 {star_player['nome']} está ON FIRE hoje!")
        sleep(1)

    forca_opp = oponente["forca"]
    prob_vitoria = (
        forca_time / (forca_time + forca_opp + 5) + prob_extra + rival_prob_bonus
    )

    print(
        f"\n⚔️  {oponente['nome']} (força: {forca_opp}) "
        f"vs {nome_time} (força: {forca_time})"
    )
    util.digitar(f"   Moral do time: {descricao_moral(moral)} ({moral}/100)")
    input("➡️  Pressione ENTER para começar...")

    vitorias_jogador = vitorias_opp = 0
    estatisticas: dict[str, dict] = {
        p["nome"]: {"kills": 0, "deaths": 0} for p in time_jogador
    }
    mapas_disponiveis = dados.MAP_POOL.copy()

    for m in range(1, 4):
        if vitorias_jogador == 2 or vitorias_opp == 2:
            break

        mapa = random.choice(mapas_disponiveis)
        mapas_disponiveis.remove(mapa)
        util.digitar(f"\n🗺️  Mapa {m}: {mapa}")
        sleep(1)

        vantagem = prob_vitoria
        nome_opp = oponente["nome"]

        # ── 1° tempo ──
        util.digitar("   🔫 Pistol round (1° tempo)...")
        sleep(1.5)
        if random.random() < vantagem:
            util.digitar(f"   ✅ {nome_time} venceu o pistol!")
            vantagem += 0.02
        else:
            util.digitar(f"   ❌ {nome_opp} leva o pistol.")
            vantagem -= 0.02
        sleep(1)

        score_j = score_o = 0
        for _ in range(const.ROUNDS_PER_HALF):
            if random.random() < vantagem:
                score_j += 1
            else:
                score_o += 1

        util.digitar(f"   📊 Half: {nome_time} [{score_j}] — [{score_o}] {nome_opp}")
        sleep(1.5)

        if coach_calls:
            vantagem_2t = _coach_call_halftime(
                score_j, score_o, vantagem, nome_time, nome_opp
            )
        else:
            vantagem_2t = 1.0 - vantagem

        # ── 2° tempo ──
        util.digitar("   🔫 Pistol round (2° tempo)...")
        sleep(1.5)
        if random.random() < vantagem_2t:
            util.digitar(f"   ✅ {nome_time} venceu o pistol da segunda metade!")
            vantagem_2t += 0.02
        else:
            util.digitar(f"   ❌ {nome_opp} leva o pistol da segunda metade.")
            vantagem_2t -= 0.02
        sleep(1)

        if random.random() < (0.08 + clutch_bonus):
            clutch_player = random.choice(time_jogador)
            util.digitar(f"   🔥 CLUTCH de {clutch_player['nome']}! Round salvo!")
            vantagem_2t += 0.08
            sleep(1.5)

        decisivo = (vitorias_jogador == 1) != (vitorias_opp == 1)
        if decisivo and bonus_evento and bonus_evento["tipo"] == "pressao":
            vantagem_2t += bonus_evento["valor"]

        coach_midmap_usado = False
        em_overtime = False

        while True:
            # condição de vitória
            if score_j >= const.WIN_SCORE and score_j - score_o >= 2:
                break
            if score_o >= const.WIN_SCORE and score_o - score_j >= 2:
                break

            # overtime trigger
            if score_j == const.OVERTIME_TRIGGER and score_o == const.OVERTIME_TRIGGER:
                em_overtime = True
                break

            # coach midmap
            if (
                coach_calls
                and not coach_midmap_usado
                and score_o - score_j >= 3
                and score_j + score_o > const.ROUNDS_PER_HALF + 2
            ):
                bonus_mid = _coach_call_midmap(score_j, score_o, nome_time, nome_opp)
                vantagem_2t = min(0.85, vantagem_2t + bonus_mid)
                coach_midmap_usado = True

            # joga 1 round
            if random.random() < vantagem_2t:
                score_j += 1
            else:
                score_o += 1

        # Overtime
        if em_overtime:
            util.digitar(f"   🔥 OVERTIME! {nome_time} {score_j}–{score_o} {nome_opp}", 0.03)
            sleep(0.8)
            
            ot_num = 1
            while abs(score_j - score_o) < 2:
                snap_j, snap_o = score_j, score_o

                # Simula 3 jogadas com vantagem do time
                for _ in range(3):
                    if random.random() < vantagem:
                        score_j += 1
                    else:
                        score_o += 1

                # Simula 3 jogadas com vantagem do adversário
                for _ in range(3):
                    if random.random() < (1.0 - vantagem):
                        score_j += 1
                    else:
                        score_o += 1

                # Determina resultado do OT
                gols_j = score_j - snap_j
                gols_o = score_o - snap_o

                if gols_j > gols_o:
                    icone = "✅"
                elif gols_j == gols_o:
                    icone = "➖"
                else:
                    icone = "❌"

                util.digitar(f"   {icone} OT#{ot_num}: {nome_time} [{score_j}] – [{score_o}] {nome_opp}", 0.03)
                
                ot_num += 1
                sleep(0.5)

        jogador_ganha = score_j > score_o
        if jogador_ganha:
            vitorias_jogador += 1
        else:
            vitorias_opp += 1

        diff = abs(score_j - score_o)
        resultado_str = "✅ VITÓRIA" if jogador_ganha else "❌ DERROTA"
        if em_overtime:
            util.digitar(
                f"   🔥 Overtime insano! {nome_time} {score_j}–{score_o} {nome_opp}  {resultado_str}"
            )
        elif (score_j == const.WIN_SCORE and score_o >= 11) or (
            score_o == const.WIN_SCORE and score_j >= 11
        ):
            util.digitar(
                f"   🔥 Final insano! {nome_time} {score_j}–{score_o} {nome_opp}  {resultado_str}"
            )
        elif diff >= 5:
            util.digitar(
                f"   💥 Domínio total! {nome_time} {score_j}–{score_o} {nome_opp}  {resultado_str}"
            )
        else:
            util.digitar(
                f"   ⚠️  Decidido nos detalhes. {nome_time} {score_j}–{score_o} {nome_opp}  {resultado_str}"
            )

        narrar_mapa(time_jogador, oponente, jogador_ganha, score_j, score_o)
        sleep(2.2)

    # Estatísticas individuais
    for p in time_jogador:
        if star_player and p["nome"] == star_player["nome"]:
            kills = random.randint(22, 35)
            deaths = random.randint(10, 20)
        else:
            kills = random.randint(15, 28)
            deaths = random.randint(12, 22)
        estatisticas[p["nome"]]["kills"] += kills
        estatisticas[p["nome"]]["deaths"] += deaths

    if vitorias_jogador < 2 and vitorias_opp < 2 and m < 3:
        util.digitar("\n⏸️ Intervalo entre os mapas...\n")
        sleep(1.5)
        input("Jogadores retornaram! Dê o start quando estiver pronto: ")

    venceu = vitorias_jogador > vitorias_opp
    util.digitar("\n🎯 RESULTADO FINAL:")
    util.digitar(f"   Placar da série: {vitorias_jogador}-{vitorias_opp}")

    if star_player:
        util.digitar(f"\n🔥 Destaque da série: {star_player['nome']} estava inspirado!")

    mvp_nome, mvp_stats = max(
        estatisticas.items(), key=lambda x: x[1]["kills"]
    )
    util.digitar(
        f"   🌟 MVP: {mvp_nome} → {mvp_stats['kills']}K / {mvp_stats['deaths']}D"
    )
    input("\n➡️  Pressione ENTER para continuar...")

    return MatchResult(
        venceu=venceu,
        placar=f"{vitorias_jogador}-{vitorias_opp}",
        mvp=mvp_nome,
        kills_por_jogador={n: s["kills"] for n, s in estatisticas.items()},
    )


def _exibir_calls(calls: list[tuple[str, str, float]], titulo: str) -> float:
    print(f"\n   📋 {titulo}")
    for i, (nome, desc, _) in enumerate(calls, 1):
        print(f"      {i}. {nome} — {desc}")

    while True:
        try:
            idx = int(input(f"   Sua call (1-{len(calls)}): ").strip()) - 1
            if 0 <= idx < len(calls):
                nome, _, bonus = calls[idx]
                sinal = "+" if bonus >= 0 else ""
                util.digitar(f"   ✔️  Call definida: {nome}  ({sinal}{int(bonus*100)}%)")
                sleep(0.8)
                return bonus
        except ValueError:
            pass
        print(f"   ❌ Digite um número entre 1 e {len(calls)}.")


# ─────────
# NARRAÇÃO
# ─────────
def narrador(momentum: int, diff: int, round_num: int) -> Optional[str]:
    if momentum >= 3:
        return random.choice(
            ["🔥 Sequência INSANA! Time embalado!", "💥 Domínio total! Não dá chance!"]
        )
    if momentum <= -3:
        return random.choice(
            ["😰 Time perdido no mapa...", "⚠️ Adversário domina completamente."]
        )
    if diff >= 4:
        return "💥 Vantagem confortável no mapa."
    if diff <= -4:
        return "😬 Situação complicada..."
    if round_num > 20:
        return "⚠️ Rounds finais! Pressão total!"
    return None


def narrar_mapa(
    time_jogador: list[dict], oponente: dict, jogador_ganha: bool, score_j: int, score_o: int
) -> None:
    destaque = random.choice(time_jogador)
    kills_destaque = random.randint(18, 30) if jogador_ganha else random.randint(10, 20)
    templates = dados.NARRACAO_VITORIA if jogador_ganha else dados.NARRACAO_DERROTA
    narr = random.choice(templates).format(
        player=destaque["nome"], role=destaque["role"], kills=kills_destaque
    )
    nomes_meu_time = {p["nome"] for p in time_jogador}
    opp_filtrado = [
        p for p in oponente["jogadores"] if p["nome"] not in nomes_meu_time
    ] or oponente["jogadores"]
    opp_dest = random.choice(opp_filtrado)

    util.digitar(f"   📢 {narr}")
    if not jogador_ganha:
        util.digitar(
            f"   ⭐ {opp_dest['nome']} do {oponente['nome']} "
            f"({opp_dest['estilo']}) dominou o mapa.")


# ────────────
# COACH CALLS
# ────────────
def _coach_call_halftime(
    score_j: int, score_o: int, vantagem: float, nome_time: str, nome_opp: str
) -> float:
    print(f"\n   ⏸️  INTERVALO — {nome_time} {score_j} — {score_o} {nome_opp}")
    vantagem_base = 1.0 - vantagem

    if score_j > score_o:
        print("   Você está VENCENDO. Como quer jogar o segundo tempo?")
        bonus = _exibir_calls(_CALLS_HALFTIME_VENCENDO, "Estratégia do 2° tempo")
    elif score_j < score_o:
        print("   Você está PERDENDO. O que o coach manda?")
        bonus = _exibir_calls(_CALLS_HALFTIME_PERDENDO, "Estratégia do 2° tempo")
    else:
        print("   Empate no intervalo. Qual a call?")
        calls_eq = _CALLS_HALFTIME_VENCENDO[:1] + _CALLS_HALFTIME_PERDENDO[:2]
        bonus = _exibir_calls(calls_eq, "Estratégia do 2° tempo")

    return min(0.85, max(0.15, vantagem_base + bonus))


def _coach_call_midmap(
    score_j: int, score_o: int, nome_time: str, nome_opp: str
) -> float:
    print(f"\n   🚨 COACH CALL — {nome_time} {score_j}–{score_o} {nome_opp}")
    print("   Time está perdendo rounds! Precisa de uma call agora:")
    return _exibir_calls(_CALLS_MIDMAP, "Ajuste tático mid-map")


_CALLS_HALFTIME_VENCENDO = [
    ("🛡️  Manter pressão", "Continuar dominando — sem relaxar.", 0.03),
    ("🎯 Eco agressivo", "Forçar rounds e acumular caixa.", 0.01),
    ("📐 Jogo posicional", "Segurar as posições e fechar o mapa.", 0.02),
]
_CALLS_HALFTIME_PERDENDO = [
    ("⚡ Rush coordenado", "Tudo em um ponto — explosivo e rápido.", 0.07),
    ("🧠 Trocar de estilo", "Adversário te leu — mudar rotinas.", 0.05),
    ("💰 Salvar dinheiro", "Eco total e preparar força pro próximo.", -0.02),
]
_CALLS_MIDMAP = [
    ("🔄 Rotação rápida", "Mudar de ponto antes que feche.", 0.06),
    ("💣 Fake + split", "Finger no A, executar no B.", 0.08),
    ("🛑 Slow it down", "Segurar o tempo, forçar erro deles.", 0.04),
    ("🔫 AWP aggression", "Awper abre ângulo e cria info.", 0.05),
]