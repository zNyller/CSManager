# ──────────────────────────────────────────────
# CONSTANTES
# ──────────────────────────────────────────────


# ──────────────────────────────────────────────
# CONSTANTES
# ──────────────────────────────────────────────
TEAM_SIZE = 5
INITIAL_BUDGET = 65_000_000
SELL_DISCOUNT = 0.70
MOMENTUM_CAP = 5
ROUNDS_PER_HALF = 12
WIN_SCORE = 13
OVERTIME_TRIGGER = 12

HLTV_BASE_POINTS: dict[str, int] = {
    "CAMPEÃO": 1000,
    "Vice-campeão": 650,
    "Semifinal": 400,
    "Quartas de Final": 200,
    "Eliminado na fase inicial": 50,
}
HLTV_DECAY_MONTHS = 12
HLTV_TIER_MULTIPLIER: dict[int, float] = {1: 1.0, 2: 0.7, 3: 0.4}
EVENTOS_POR_TEMPORADA = 6