"""
CS2 Manager – career.py
Módulo de Modo Carreira:
  - Sistema de Fama/Reputação
  - XP e evolução de jogadores
  - Rivalidades dinâmicas
  - Manchetes entre torneios
  - Objetivos elaborados de temporada
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Optional


# ══════════════════════════════════════════════════════════════════
# CONSTANTES
# ══════════════════════════════════════════════════════════════════

# Fama
FAMA_CAP = 100
FAMA_INICIAL = 10

FAMA_DELTA: dict[str, int] = {
    "CAMPEÃO_S1":            +25,
    "CAMPEÃO_T2":            +15,
    "Vice-campeão_S1":       +12,
    "Vice-campeão_T2":       +8,
    "Semifinal_S1":          +7,
    "Semifinal_T2":          +4,
    "Quartas de Final_S1":   +3,
    "Quartas de Final_T2":   +2,
    "Eliminado_S1":          -5,
    "Eliminado_T2":          -2,
}

FAMA_BENEFICIOS: dict[str, tuple[int, str]] = {
    "Estreante":   (0,  "Nenhum benefício especial."),
    "Conhecido":   (20, "+5% de desconto em contratações."),
    "Respeitado":  (40, "Jogadores de alto nível aceitam propostas mais facilmente."),
    "Famoso":      (60, "Wildcards em torneios S-Tier. Narração especial na mídia."),
    "Lendário":    (80, "Jogadores pagam para jogar com você. Bônus de moral permanente."),
}

# XP
XP_POR_KILL        = 2
XP_POR_MVP         = 50
XP_POR_VITORIA     = 20
XP_POR_CAMPEONATO  = 150
XP_PARA_SUBIR_NIVEL = 200      # XP necessário por nível
HABILIDADE_CAP     = 99

# Rivalidades
RIVAL_THRESHOLD_MATCHES  = 3   # quantas partidas para forjar rivalidade
RIVAL_THRESHOLD_WINS     = 2   # (do rival contra você) para virar arqui-rival
RIVAL_BONUS_FAMA_VITORIA = 5
RIVAL_PRESSAO_DERROTA    = -3  # delta de moral ao perder pro rival


# ══════════════════════════════════════════════════════════════════
# DATACLASSES
# ══════════════════════════════════════════════════════════════════

@dataclass
class PlayerCareer:
    """Dados de carreira individuais de um jogador."""
    nome: str
    xp: int = 0
    nivel: int = 1
    kills_totais: int = 0
    mvps_totais: int = 0
    torneios_disputados: int = 0
    titulos: int = 0

    def xp_para_proximo(self) -> int:
        return XP_PARA_SUBIR_NIVEL * self.nivel

    def checar_levelup(self) -> bool:
        """Retorna True se subiu de nível. Incrementa atributo externamente."""
        if self.xp >= self.xp_para_proximo():
            self.xp -= self.xp_para_proximo()
            self.nivel += 1
            return True
        return False

    def adicionar_xp(self, kills: int, foi_mvp: bool, venceu: bool,
                     foi_campeao: bool = False) -> int:
        """Adiciona XP e retorna total ganho nesta sessão."""
        ganho = kills * XP_POR_KILL
        if foi_mvp:
            ganho += XP_POR_MVP
        if venceu:
            ganho += XP_POR_VITORIA
        if foi_campeao:
            ganho += XP_POR_CAMPEONATO
        self.xp += ganho
        self.kills_totais += kills
        if foi_mvp:
            self.mvps_totais += 1
        return ganho


@dataclass
class RivalryRecord:
    """Histórico de confrontos contra um time rival."""
    nome_rival: str
    partidas: int = 0
    vitorias_jogador: int = 0
    derrotas_jogador: int = 0
    arqui_rival: bool = False       # rivais que te derrotaram 2+ vezes
    ultimo_resultado: Optional[bool] = None  # True = você ganhou

    @property
    def saldo(self) -> int:
        return self.vitorias_jogador - self.derrotas_jogador

    def nivel_rivalidade(self) -> str:
        if self.arqui_rival:
            return "⚔️  ARQUI-RIVAL"
        if self.partidas >= RIVAL_THRESHOLD_MATCHES:
            return "🔥 Rival"
        return "👀 Observando"


@dataclass
class Objetivo:
    """Um objetivo de temporada com progresso rastreável."""
    id: str
    descricao: str
    tipo: str           # "hltv", "prize", "titulo", "rival", "semifinal", "top5"
    meta: int           # valor alvo
    atual: int = 0
    concluido: bool = False
    recompensa_desc: str = ""
    recompensa_valor: int = 0   # em dólares ou pts de fama

    @property
    def progresso_pct(self) -> int:
        if self.meta == 0:
            return 100
        return min(100, int(self.atual / self.meta * 100))

    def barra(self, largura: int = 20) -> str:
        preenchido = int(self.progresso_pct / 100 * largura)
        return f"[{'█' * preenchido}{'░' * (largura - preenchido)}] {self.progresso_pct}%"


@dataclass
class CareerState:
    """Estado completo do modo carreira — integra ao GameState principal."""

    # Fama
    fama: int = FAMA_INICIAL

    # Jogadores: dict nome → PlayerCareer
    careers: dict[str, PlayerCareer] = field(default_factory=dict)

    # Rivalidades: dict nome_rival → RivalryRecord
    rivalidades: dict[str, RivalryRecord] = field(default_factory=dict)

    # Objetivos da temporada atual
    objetivos: list[Objetivo] = field(default_factory=list)

    # Manchetes acumuladas (últimas 10)
    manchetes: list[str] = field(default_factory=list)

    # Estatísticas globais de carreira
    titulos_totais: int = 0
    finais_disputadas: int = 0
    torneios_totais: int = 0

    # ── helpers de fama ──────────────────────────────────────────

    def tier_fama(self) -> str:
        for nome, (minimo, _) in reversed(list(FAMA_BENEFICIOS.items())):
            if self.fama >= minimo:
                return nome
        return "Estreante"

    def beneficio_fama(self) -> str:
        return FAMA_BENEFICIOS[self.tier_fama()][1]

    def desconto_contratacao(self) -> float:
        """Retorna fator de desconto (0.0 = sem desconto, 0.05 = 5%)."""
        if self.fama >= 20:
            return 0.05
        return 0.0

    def bonus_moral_permanente(self) -> int:
        """Lendários ganham +5 de moral base."""
        return 5 if self.fama >= 80 else 0

    def ajustar_fama(self, fase: str, tier: int) -> int:
        """Ajusta fama baseado na fase e tier. Retorna delta."""
        # Normaliza a chave para as prefixadas com Eliminado
        fase_norm = fase
        if fase.startswith("Eliminado"):
            fase_norm = "Eliminado"
        chave = f"{fase_norm}_S{tier}" if tier == 1 else f"{fase_norm}_T{tier}"
        delta = FAMA_DELTA.get(chave, 0)
        self.fama = max(0, min(FAMA_CAP, self.fama + delta))
        return delta

    # ── helpers de carreira de jogadores ────────────────────────

    def garantir_career(self, nome: str) -> PlayerCareer:
        if nome not in self.careers:
            self.careers[nome] = PlayerCareer(nome=nome)
        return self.careers[nome]

    def registrar_partida_jogador(self, jogador: dict, kills: int,
                                   foi_mvp: bool, venceu: bool,
                                   foi_campeao: bool = False) -> tuple[int, bool]:
        """
        Registra kills/MVP de um jogador, aplica XP e checa levelup.
        Retorna (xp_ganho, subiu_de_nivel).
        Modifica jogador['habilidade'] in-place se subir de nível.
        """
        career = self.garantir_career(jogador["nome"])
        xp_ganho = career.adicionar_xp(kills, foi_mvp, venceu, foi_campeao)
        subiu = career.checar_levelup()
        if subiu and jogador["habilidade"] < HABILIDADE_CAP:
            jogador["habilidade"] += 1
        return xp_ganho, subiu

    # ── helpers de rivalidade ────────────────────────────────────

    def registrar_confronto(self, nome_rival: str, venceu: bool) -> RivalryRecord:
        if nome_rival not in self.rivalidades:
            self.rivalidades[nome_rival] = RivalryRecord(nome_rival=nome_rival)
        rec = self.rivalidades[nome_rival]
        rec.partidas += 1
        rec.ultimo_resultado = venceu
        if venceu:
            rec.vitorias_jogador += 1
        else:
            rec.derrotas_jogador += 1
        # Forja arqui-rival se derrotou você 2+ vezes em ≥3 partidas
        if rec.derrotas_jogador >= RIVAL_THRESHOLD_WINS and rec.partidas >= RIVAL_THRESHOLD_MATCHES:
            rec.arqui_rival = True
        return rec

    def rivais_ativos(self) -> list[RivalryRecord]:
        return [r for r in self.rivalidades.values()
                if r.partidas >= RIVAL_THRESHOLD_MATCHES]

    def e_rival(self, nome_time: str) -> bool:
        r = self.rivalidades.get(nome_time)
        return r is not None and r.partidas >= RIVAL_THRESHOLD_MATCHES

    # ── helpers de manchetes ─────────────────────────────────────

    def adicionar_manchete(self, texto: str) -> None:
        self.manchetes.insert(0, texto)
        self.manchetes = self.manchetes[:10]

    # ── serialização ─────────────────────────────────────────────

    def to_dict(self) -> dict:
        return {
            "fama": self.fama,
            "careers": {k: vars(v) for k, v in self.careers.items()},
            "rivalidades": {k: vars(v) for k, v in self.rivalidades.items()},
            "objetivos": [vars(o) for o in self.objetivos],
            "manchetes": self.manchetes,
            "titulos_totais": self.titulos_totais,
            "finais_disputadas": self.finais_disputadas,
            "torneios_totais": self.torneios_totais,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "CareerState":
        cs = cls()
        cs.fama = d.get("fama", FAMA_INICIAL)
        cs.careers = {k: PlayerCareer(**v) for k, v in d.get("careers", {}).items()}
        cs.rivalidades = {k: RivalryRecord(**v)
                          for k, v in d.get("rivalidades", {}).items()}
        cs.objetivos = [Objetivo(**o) for o in d.get("objetivos", [])]
        cs.manchetes = d.get("manchetes", [])
        cs.titulos_totais = d.get("titulos_totais", 0)
        cs.finais_disputadas = d.get("finais_disputadas", 0)
        cs.torneios_totais = d.get("torneios_totais", 0)
        return cs


# ══════════════════════════════════════════════════════════════════
# SISTEMA DE OBJETIVOS
# ══════════════════════════════════════════════════════════════════

def gerar_objetivos_temporada(temporada: int, career: CareerState) -> list[Objetivo]:
    """Gera objetivos progressivos por temporada."""
    objs: list[Objetivo] = []

    if temporada == 1:
        objs = [
            Objetivo("hltv_t1", "Alcançar 150 pts no ranking HLTV",
                     "hltv", 150, recompensa_desc="+$3M de patrocinador",
                     recompensa_valor=3_000_000),
            Objetivo("semifinal_t1", "Chegar a pelo menos 1 semifinal",
                     "semifinal", 1, recompensa_desc="+10 de Fama",
                     recompensa_valor=10),
            Objetivo("prize_t1", "Acumular $75K em prize money",
                     "prize", 75_000, recompensa_desc="+$1M de bônus",
                     recompensa_valor=1_000_000),
        ]
    elif temporada == 2:
        objs = [
            Objetivo("hltv_t2", "Alcançar 350 pts HLTV (Top 20)",
                     "hltv", 350, recompensa_desc="+$5M + desconto em contratações",
                     recompensa_valor=5_000_000),
            Objetivo("titulo_t2", "Conquistar 1 título de torneio",
                     "titulo", 1, recompensa_desc="+20 de Fama",
                     recompensa_valor=20),
            Objetivo("rival_t2", "Vencer um arqui-rival",
                     "rival", 1, recompensa_desc="+15 de Fama + $2M",
                     recompensa_valor=2_000_000),
        ]
    elif temporada == 3:
        objs = [
            Objetivo("hltv_t3", "Entrar no Top 10 (500 pts HLTV)",
                     "hltv", 500, recompensa_desc="+$8M de patrocinador premium",
                     recompensa_valor=8_000_000),
            Objeto_final := Objetivo("final_t3", "Disputar 2 finais de torneio",
                     "final", 2, recompensa_desc="+25 de Fama",
                     recompensa_valor=25),
            Objetivo("prize_t3", "Acumular $350K em prize money",
                     "prize", 350_000, recompensa_desc="+$3M de bônus",
                     recompensa_valor=3_000_000),
        ]
        # Python walrus workaround: garantir que o objeto foi criado corretamente
        objs = [o for o in objs if isinstance(o, Objetivo)]
    else:
        fama_meta = min(FAMA_CAP, career.fama + 20)
        objs = [
            Objetivo(f"top5_t{temporada}", "Alcançar Top 5 HLTV (700 pts)",
                     "top5", 700, recompensa_desc="+$10M + status Lendário",
                     recompensa_valor=10_000_000),
            Objetivo(f"titulo2_t{temporada}", f"Conquistar 2 títulos na temporada",
                     "titulo", 2, recompensa_desc="+30 de Fama",
                     recompensa_valor=30),
            Objetivo(f"fama_t{temporada}", f"Atingir {fama_meta} de Fama",
                     "fama_alvo", fama_meta, recompensa_desc="+$5M de contrato global",
                     recompensa_valor=5_000_000),
        ]

    return objs


def atualizar_objetivos(career: CareerState, tipo: str, valor: int = 1,
                         nome_rival: str = "") -> list[Objetivo]:
    """
    Atualiza progresso dos objetivos do tipo informado.
    Retorna lista de objetivos recém-concluídos.
    """
    concluidos: list[Objetivo] = []
    for obj in career.objetivos:
        if obj.concluido:
            continue
        if obj.tipo == tipo:
            if tipo == "rival" and nome_rival:
                # Só conta se o rival for arqui-rival
                rec = career.rivalidades.get(nome_rival)
                if rec and rec.arqui_rival:
                    obj.atual = min(obj.meta, obj.atual + 1)
            elif tipo == "fama_alvo":
                obj.atual = valor   # valor absoluto
            else:
                obj.atual = min(obj.meta, obj.atual + valor)
            if obj.atual >= obj.meta:
                obj.concluido = True
                concluidos.append(obj)
    return concluidos


# ══════════════════════════════════════════════════════════════════
# GERADOR DE MANCHETES
# ══════════════════════════════════════════════════════════════════

_TITULOS_VITORIA_STIER = [
    "🏆 {time} CONQUISTA O {torneio} EM FINAL ÉPICA!",
    "👑 {time} É CAMPEÃO! Comunidade em choque com a performance.",
    "🔥 DOMINÂNCIA TOTAL: {time} levanta o troféu do {torneio}.",
]
_TITULOS_VITORIA_T2 = [
    "✅ {time} fatura título do {torneio} e sobe no ranking.",
    "💪 Consistência premiada: {time} conquista o {torneio}.",
]
_TITULOS_DERROTA_FINAL = [
    "😔 {time} perde a final do {torneio} e fica com o vice.",
    "💔 Tão perto... {time} cai na grande final.",
]
_TITULOS_ELIMINACAO_PRECOCE = [
    "📉 Decepcão: {time} eliminado cedo no {torneio}.",
    "⚠️ {time} desapontou em {torneio}. Precisa reagir.",
]
_TITULOS_RIVAL = [
    "⚔️ CLÁSSICO! {time} vence o arqui-rival {rival} em partida tensa.",
    "🔥 Revanche! {time} destrói {rival} e vinga derrota anterior.",
    "😤 {rival} VENCE o clássico contra {time}. Torcida em choque.",
]
_TITULOS_ASCENSAO = [
    "📈 {time} entra no Top {pos} do ranking HLTV pela primeira vez!",
    "🚀 Ascensão meteórica: {time} já está no Top {pos} mundial.",
]
_TITULOS_FAMA = [
    "🌟 {time} se torna o time mais popular da temporada!",
    "📸 {time} em todos os holofotes — patrocinadores disputam contrato.",
]
_TITULOS_LEVELUP = [
    "💡 {jogador} em evolução constante — analistas elogiam crescimento.",
    "⭐ {jogador} está se tornando um dos melhores do circuito.",
]


def gerar_manchete_torneio(nome_time: str, torneio: str,
                            colocacao: str, tier: int) -> str:
    if colocacao == "CAMPEÃO":
        pool = _TITULOS_VITORIA_STIER if tier == 1 else _TITULOS_VITORIA_T2
    elif "Vice" in colocacao or "Final" in colocacao:
        pool = _TITULOS_DERROTA_FINAL
    else:
        pool = _TITULOS_ELIMINACAO_PRECOCE
    return random.choice(pool).format(time=nome_time, torneio=torneio)


def gerar_manchete_rival(nome_time: str, rival: str, venceu: bool) -> str:
    pool = _TITULOS_RIVAL
    txt = random.choice(pool)
    if not venceu and "{time} vence" in txt:
        txt = f"😤 {rival} VENCE o clássico contra {nome_time}. Torcida em choque."
    return txt.format(time=nome_time, rival=rival)


def gerar_manchete_ascensao(nome_time: str, posicao_label: str) -> str:
    # extrai número da posição do label HLTV
    pos = posicao_label.split()[0].replace("#", "")
    return random.choice(_TITULOS_ASCENSAO).format(time=nome_time, pos=pos)


def gerar_manchete_levelup(jogador_nome: str) -> str:
    return random.choice(_TITULOS_LEVELUP).format(jogador=jogador_nome)


def gerar_manchete_fama(nome_time: str) -> str:
    return random.choice(_TITULOS_FAMA).format(time=nome_time)


# ══════════════════════════════════════════════════════════════════
# EXIBIÇÃO
# ══════════════════════════════════════════════════════════════════

def exibir_fama(career: CareerState, nome_time: str) -> None:
    from main import separador, digitar  # import tardio para evitar circular
    separador("=", 62)
    print(f"  🌟 REPUTAÇÃO DE {nome_time.upper()}")
    separador("-", 62)
    tier = career.tier_fama()
    barra_fama = int(career.fama / FAMA_CAP * 30)
    print(f"  Fama : {career.fama}/{FAMA_CAP}  "
          f"[{'█' * barra_fama}{'░' * (30 - barra_fama)}]")
    print(f"  Tier : {tier}")
    print(f"  Bônus: {career.beneficio_fama()}")
    separador("-", 62)
    print(f"  🏆 Títulos totais  : {career.titulos_totais}")
    print(f"  🥈 Finais disputadas: {career.finais_disputadas}")
    print(f"  🎮 Torneios jogados : {career.torneios_totais}")
    separador("=", 62)


def exibir_careers_jogadores(career: CareerState,
                              time_jogador: list[dict]) -> None:
    from main import separador
    separador("=", 72)
    print(f"  📈 EVOLUÇÃO DOS JOGADORES")
    separador("-", 72)
    print(f"  {'Nome':<14} {'Role':<9} {'Hab':>4}  {'Nível':>6}  "
          f"{'XP':>6}  {'Próx':>6}  {'Kills':>6}  {'MVPs':>5}")
    separador("-", 72)
    for p in time_jogador:
        c = career.garantir_career(p["nome"])
        proximo = c.xp_para_proximo()
        print(f"  {p['nome']:<14} {p['role']:<9} {p['habilidade']:>4}  "
              f"  Lv{c.nivel:<4}  {c.xp:>6}  {proximo:>6}  "
              f"{c.kills_totais:>6}  {c.mvps_totais:>5}")
    separador("=", 72)


def exibir_rivalidades(career: CareerState) -> None:
    from main import separador
    rivais = career.rivais_ativos()
    separador("=", 62)
    print("  ⚔️  RIVALIDADES")
    separador("-", 62)
    if not rivais:
        print("  Nenhuma rivalidade estabelecida ainda.")
    else:
        print(f"  {'Time':<22} {'Status':<16} {'P':>3} {'V':>3} {'D':>3} {'Saldo':>6}")
        separador("-", 62)
        for r in sorted(rivais, key=lambda x: x.partidas, reverse=True):
            saldo_str = f"+{r.saldo}" if r.saldo > 0 else str(r.saldo)
            print(f"  {r.nome_rival:<22} {r.nivel_rivalidade():<16} "
                  f"{r.partidas:>3} {r.vitorias_jogador:>3} {r.derrotas_jogador:>3} "
                  f"{saldo_str:>6}")
    separador("=", 62)


def exibir_objetivos(career: CareerState, hltv_pts: int,
                     prize_temp: int) -> None:
    from main import separador
    # Sincroniza valores absolutos antes de exibir
    for obj in career.objetivos:
        if obj.tipo == "hltv":
            obj.atual = min(obj.meta, hltv_pts)
        elif obj.tipo == "prize":
            obj.atual = min(obj.meta, prize_temp)
        elif obj.tipo == "fama_alvo":
            obj.atual = career.fama

    separador("=", 62)
    print("  🎯 OBJETIVOS DA TEMPORADA")
    separador("-", 62)
    for obj in career.objetivos:
        icone = "✅" if obj.concluido else "🔲"
        print(f"\n  {icone} {obj.descricao}")
        print(f"     {obj.barra(24)}")
        if obj.recompensa_desc:
            print(f"     🎁 Recompensa: {obj.recompensa_desc}")
    separador("=", 62)


def exibir_manchetes(career: CareerState) -> None:
    from main import separador
    separador("=", 62)
    print("  📰 ÚLTIMAS MANCHETES")
    separador("-", 62)
    if not career.manchetes:
        print("  Nenhuma manchete ainda.")
    else:
        for i, m in enumerate(career.manchetes[:6], 1):
            print(f"  {i}. {m}")
    separador("=", 62)


# ══════════════════════════════════════════════════════════════════
# INTEGRAÇÃO PÓS-TORNEIO
# ══════════════════════════════════════════════════════════════════

def processar_resultado_torneio(
        career: CareerState,
        nome_time: str,
        torneio: str,
        tier: int,
        colocacao: str,
        historico_partidas: list[tuple[str, bool, str]],
        time_jogador: list[dict],
        mvp_nome: str,
        hltv_score_atual: int,
        hltv_label_anterior: str,
        hltv_label_novo: str,
        prize_temporada_total: int,
        estado_moral: int,
) -> tuple[int, int]:
    """
    Processa TUDO após um torneio:
      - Atualiza fama
      - XP dos jogadores
      - Rivalidades
      - Objetivos
      - Manchetes
    Retorna (delta_fama, bonus_orcamento_objetivos).
    """
    bonus_orcamento = 0
    foi_campeao     = colocacao == "CAMPEÃO"
    chegou_final    = foi_campeao or "Vice" in colocacao or colocacao == "FINAL"

    # ── Fama ─────────────────────────────────────────────────────
    delta_fama = career.ajustar_fama(colocacao, tier)
    career.torneios_totais += 1
    if foi_campeao:
        career.titulos_totais += 1
    if chegou_final:
        career.finais_disputadas += 1

    # ── Manchete do torneio ───────────────────────────────────────
    manchete = gerar_manchete_torneio(nome_time, torneio, colocacao, tier)
    career.adicionar_manchete(manchete)

    # ── Manchete de ascensão no ranking ──────────────────────────
    if hltv_label_novo != hltv_label_anterior:
        career.adicionar_manchete(
            gerar_manchete_ascensao(nome_time, hltv_label_novo)
        )

    # ── Manchete de fama alta ─────────────────────────────────────
    if career.fama >= 60 and delta_fama > 0:
        career.adicionar_manchete(gerar_manchete_fama(nome_time))

    # ── XP dos jogadores + levelups ──────────────────────────────
    for p in time_jogador:
        kills_estimados = random.randint(18, 35) if foi_campeao else random.randint(10, 28)
        foi_mvp   = (p["nome"] == mvp_nome)
        xp_ganho, subiu = career.registrar_partida_jogador(
            p, kills_estimados, foi_mvp, True, foi_campeao
        )
        if subiu:
            career.adicionar_manchete(gerar_manchete_levelup(p["nome"]))
            print(f"   📈 LEVELUP! {p['nome']} subiu para Lv{career.careers[p['nome']].nivel} "
                  f"e ganhou +1 habilidade! ({p['habilidade']})")

    # ── Rivalidades ───────────────────────────────────────────────
    for nome_oponente, venceu, _ in historico_partidas:
        rec = career.registrar_confronto(nome_oponente, venceu)
        if rec.partidas == RIVAL_THRESHOLD_MATCHES:
            print(f"\n   ⚔️  RIVALIDADE ESTABELECIDA com {nome_oponente}!")
        if rec.arqui_rival and rec.partidas == RIVAL_THRESHOLD_MATCHES:
            print(f"   🔥 {nome_oponente} é agora seu ARQUI-RIVAL!")
            career.adicionar_manchete(
                f"⚔️ {nome_oponente} declarado ARQUI-RIVAL de {nome_time}!"
            )

        if rec.partidas >= RIVAL_THRESHOLD_MATCHES:
            manchete_r = gerar_manchete_rival(nome_time, nome_oponente, venceu)
            career.adicionar_manchete(manchete_r)

        # Objetivo de vencer rival
        if venceu and rec.arqui_rival:
            novos = atualizar_objetivos(career, "rival",
                                        nome_rival=nome_oponente)
            for obj in novos:
                _aplicar_recompensa_objetivo(career, obj, nome_time)
                bonus_orcamento += obj.recompensa_valor if obj.tipo != "fama_alvo" else 0

    # ── Objetivos genéricos ───────────────────────────────────────
    if foi_campeao:
        novos = atualizar_objetivos(career, "titulo")
        for obj in novos:
            _aplicar_recompensa_objetivo(career, obj, nome_time)
            bonus_orcamento += obj.recompensa_valor

    if chegou_final:
        novos = atualizar_objetivos(career, "final")
        for obj in novos:
            _aplicar_recompensa_objetivo(career, obj, nome_time)
            bonus_orcamento += obj.recompensa_valor

    # Semifinal ou melhor
    if colocacao in ("CAMPEÃO", "Vice-campeão", "Semifinal"):
        novos = atualizar_objetivos(career, "semifinal")
        for obj in novos:
            _aplicar_recompensa_objetivo(career, obj, nome_time)
            bonus_orcamento += obj.recompensa_valor

    # HLTV e prize são verificados na exibição (valores absolutos)
    novos_hltv = atualizar_objetivos(career, "hltv", hltv_score_atual)
    for obj in novos_hltv:
        _aplicar_recompensa_objetivo(career, obj, nome_time)
        bonus_orcamento += obj.recompensa_valor

    novos_prize = atualizar_objetivos(career, "prize", prize_temporada_total)
    for obj in novos_prize:
        _aplicar_recompensa_objetivo(career, obj, nome_time)
        bonus_orcamento += obj.recompensa_valor

    novos_top5 = atualizar_objetivos(career, "top5", hltv_score_atual)
    for obj in novos_top5:
        _aplicar_recompensa_objetivo(career, obj, nome_time)
        bonus_orcamento += obj.recompensa_valor

    return delta_fama, bonus_orcamento


def _aplicar_recompensa_objetivo(career: CareerState,
                                  obj: Objetivo,
                                  nome_time: str) -> None:
    """Exibe notificação e aplica recompensas de fama."""
    print(f"\n   🎯 OBJETIVO CONCLUÍDO: {obj.descricao}")
    print(f"   🎁 Recompensa: {obj.recompensa_desc}")
    career.adicionar_manchete(
        f"🏅 {nome_time} cumpriu o objetivo: '{obj.descricao}'!"
    )
    # Se a recompensa for de fama (guardada como pts de fama)
    if obj.tipo in ("semifinal", "titulo", "rival", "final") and obj.recompensa_valor <= 30:
        career.fama = min(FAMA_CAP, career.fama + obj.recompensa_valor)


# ══════════════════════════════════════════════════════════════════
# EFEITOS DE RIVALIDADE NA PARTIDA
# ══════════════════════════════════════════════════════════════════

def modificadores_rivalidade(career: CareerState,
                              nome_oponente: str,
                              moral_atual: int) -> tuple[float, int]:
    """
    Retorna (bonus_prob_vitoria, delta_moral_pre_partida) baseados na rivalidade.
    Exibe mensagem na tela se for uma partida de rivalidade.
    """
    if not career.e_rival(nome_oponente):
        return 0.0, 0

    rec = career.rivalidades[nome_oponente]
    print(f"\n   ⚔️  PARTIDA DE RIVALIDADE contra {nome_oponente}!")
    print(f"   Histórico: {rec.vitorias_jogador}V – {rec.derrotas_jogador}D  "
          f"({rec.nivel_rivalidade()})")

    if rec.arqui_rival:
        print(f"   🔥 ARQUI-RIVAL! A pressão é máxima.")
        # Arqui-rival: pequeno nerf (eles te dominaram) mas bônus se vencer
        return -0.03, -5
    else:
        # Rival comum: motivação extra
        print(f"   💪 Rival clássico — time motivado!")
        return +0.02, +5