# ====================== CONFIGURAÇÃO DO MINIGAME ======================
print("=" * 70)
print("🚀 MINIGAME: COUNTER-STRIKE 2 - MANAGER 2026 🚀")
print("=" * 70)
print("\nRegras:")
print("• Orçamento inicial: $65.000.000")
print("• Contrate EXATAMENTE 5 jogadores da lista de transferências")
print("• Time equilibrado = pelo menos 1 AWPer + 1 IGL (+buff!)")
print("• Ganhe prize money nos torneios e evolua seu time!")
print("=" * 70)

# ====================== MAPAS ======================
MAP_POOL = ["Dust2", "Mirage", "Inferno", "Nuke", "Ancient", "Anubis", "Overpass"]

# ====================== LISTA DE TRANSFERÊNCIAS ======================
TRANSFER_LIST = [
    # Estrelas mundiais
    {"nome": "ZywOo",     "role": "AWPer",   "habilidade": 98, "preco": 28000000, "nacionalidade": "FR"},
    {"nome": "donk",      "role": "Rifler",  "habilidade": 97, "preco": 26000000, "nacionalidade": "RU"},
    {"nome": "m0NESY",    "role": "AWPer",   "habilidade": 95, "preco": 23000000, "nacionalidade": "RU"},
    {"nome": "ropz",      "role": "Rifler",  "habilidade": 94, "preco": 19000000, "nacionalidade": "ET"},
    {"nome": "NiKo",      "role": "Rifler",  "habilidade": 93, "preco": 18000000, "nacionalidade": "BO"},
    {"nome": "sh1ro",     "role": "AWPer",   "habilidade": 93, "preco": 16000000, "nacionalidade": "RU"},
    {"nome": "flameZ",    "role": "Entry",   "habilidade": 91, "preco": 13000000, "nacionalidade": "IR"},
    {"nome": "apEX",      "role": "IGL",     "habilidade": 88, "preco": 10500000, "nacionalidade": "FR"},
    {"nome": "w0nderful", "role": "Rifler",  "habilidade": 90, "preco": 11500000, "nacionalidade": "UK"},
    {"nome": "b1t",       "role": "Rifler",  "habilidade": 90, "preco": 12500000, "nacionalidade": "UK"},
    {"nome": "jL",        "role": "Entry",   "habilidade": 87, "preco": 10000000, "nacionalidade": "LT"},
    # Brasileiros top
    {"nome": "yuurih",    "role": "Rifler",  "habilidade": 90, "preco": 12500000, "nacionalidade": "BR"},
    {"nome": "snow",      "role": "Entry",   "habilidade": 88, "preco": 10000000, "nacionalidade": "BR"},
    {"nome": "KSCERATO",  "role": "Rifler",  "habilidade": 89, "preco": 11500000, "nacionalidade": "BR"},
    {"nome": "VINI",      "role": "Entry",   "habilidade": 87, "preco":  9500000, "nacionalidade": "BR"},
    {"nome": "biguzera",  "role": "IGL",     "habilidade": 87, "preco":  9500000, "nacionalidade": "BR"},
    {"nome": "saffee",    "role": "Rifler",  "habilidade": 86, "preco":  8500000, "nacionalidade": "BR"},
    {"nome": "kauez",     "role": "Rifler",  "habilidade": 85, "preco":  7500000, "nacionalidade": "BR"},
    {"nome": "FalleN",    "role": "IGL",     "habilidade": 85, "preco":  8000000, "nacionalidade": "BR"},
    {"nome": "chelo",     "role": "Rifler",  "habilidade": 84, "preco":  7000000, "nacionalidade": "BR"},
    {"nome": "drop",      "role": "Entry",   "habilidade": 86, "preco":  8000000, "nacionalidade": "BR"},
    {"nome": "VENOMZERA", "role": "Rifler",  "habilidade": 84, "preco":  6500000, "nacionalidade": "BR"},
    {"nome": "latto",     "role": "AWPer",   "habilidade": 83, "preco":  6200000, "nacionalidade": "BR"},
    {"nome": "noway",     "role": "Support", "habilidade": 82, "preco":  5500000, "nacionalidade": "BR"},
    {"nome": "arT",       "role": "IGL",     "habilidade": 84, "preco":  7000000, "nacionalidade": "BR"},
    {"nome": "dumau",     "role": "Rifler",  "habilidade": 83, "preco":  6500000, "nacionalidade": "BR"},
    # Internacionais
    {"nome": "blameF",    "role": "IGL",     "habilidade": 85, "preco":  8000000, "nacionalidade": "DK"},
    {"nome": "twistzz",   "role": "Rifler",  "habilidade": 87, "preco":  9500000, "nacionalidade": "CN"},
    {"nome": "HeavyGod",      "role": "Rifler",  "habilidade": 88, "preco": 9600000, "nacionalidade": "IR"},
    {"nome": "zweih",     "role": "Rifler", "habilidade": 84, "preco": 6800000, "nacionalidade": "RU"},
    {"nome": "Spinx",     "role": "Support", "habilidade": 85, "preco":  7500000, "nacionalidade": "IR"},
    {"nome": "SunPayus",  "role": "AWPer",   "habilidade": 82, "preco":  5800000, "nacionalidade": "ES"},
    {"nome": "Jame",      "role": "AWPer",   "habilidade": 86, "preco":  7800000, "nacionalidade": "RU"},
    {"nome": "saadzin",   "role": "AWPer",   "habilidade": 84, "preco":  6800000, "nacionalidade": "BR"},
    {"nome": "EliGE",     "role": "Rifler",  "habilidade": 85, "preco":  8000000, "nacionalidade": "EU"},
    {"nome": "huNter-",   "role": "Entry",   "habilidade": 85, "preco":  8800000, "nacionalidade": "BO"},
    {"nome": "malbs",     "role": "Entry",   "habilidade": 87, "preco":  9200000, "nacionalidade": "CO"},
    {"nome": "910",       "role": "AWPer",   "habilidade": 90, "preco":  9800000, "nacionalidade": "MO"},
]

# ====================== TIMES REAIS COM COMPOSIÇÃO ======================
REAL_TEAMS = [
    {
        "nome": "Team Vitality", "forca": 99,
        "jogadores": [
            {"nome": "ZywOo",  "role": "AWPer",  "estilo": "sniper letal"},
            {"nome": "apEX",   "role": "IGL",    "estilo": "caller estratégico"},
            {"nome": "flameZ", "role": "Entry",  "estilo": "abridor agressivo"},
            {"nome": "ropz",  "role": "Support","estilo": "lurker 5-Stars"},
            {"nome": "mezii",  "role": "Rifler", "estilo": "rifle consistente"},
        ]
    },
    {
        "nome": "Parivision", "forca": 93,
        "jogadores": [
            {"nome": "Jame", "role": "IGL", "estilo": "IGL gelaaaado"},
            {"nome": "BELCHONOKK", "role": "Entry", "estilo": "entry agressivo"},
            {"nome": "xiELO", "role": "Rifler", "estilo": "rifler raçudo"},
            {"nome": "nota", "role": "Support", "estilo": "suporte esquentado"},
            {"nome": "zweih", "role": "Rifler", "estilo": "âncora disciplinado"}
        ]
    },
    {
        "nome": "Team Spirit", "forca": 94,
        "jogadores": [
            {"nome": "donk",   "role": "Rifler", "estilo": "fragger insano"},
            {"nome": "sh1ro",  "role": "AWPer",  "estilo": "awper preciso"},
            {"nome": "tN1r","role": "Rifler",    "estilo": "entry agressivo"},
            {"nome": "magixx", "role": "Rifler", "estilo": "clutch player"},
            {"nome": "zont1x", "role": "IGL",  "estilo": "tático disciplinado"},
        ]
    },
    {
        "nome": "Falcons", "forca": 93,
        "jogadores": [
            {"nome": "kyxsan","role": "IGL",    "estilo": "veterano experiente"},
            {"nome": "kyosuke",    "role": "Rifler", "estilo": "rifle explosivo"},
            {"nome": "M0nesy",   "role": "AWPer",  "estilo": "awper estrela"},
            {"nome": "Niko",  "role": "Rifler", "estilo": "mecânica impecável"},
            {"nome": "TeSeS",    "role": "Rifler", "estilo": "consistência máxima"},
        ]
    },
    {
        "nome": "FaZe Clan", "forca": 92,
        "jogadores": [
            {"nome": "karrigan","role": "IGL",    "estilo": "veterano experiente"},
            {"nome": "twistzz",    "role": "Rifler", "estilo": "rifle explosivo"},
            {"nome": "broky",   "role": "AWPer",  "estilo": "awper dual-role"},
            {"nome": "frozen",  "role": "Rifler", "estilo": "mecânica impecável"},
            {"nome": "jac0b",    "role": "Rifler", "estilo": "consistência máxima"},
        ]
    },
    {
        "nome": "G2 Esports", "forca": 92,
        "jogadores": [
            {"nome": "SunPayus",  "role": "AWPer",  "estilo": "awper constante"},
            {"nome": "NertZ",    "role": "Rifler", "estilo": "rifler sólido"},
            {"nome": "huNter-", "role": "IGL",  "estilo": "tático experiente"},
            {"nome": "HeavyGod",      "role": "Entry",  "estilo": "entry perigoso"},
            {"nome": "MATYS", "role": "Rifler", "estilo": "rifle inteligente"},
        ]
    },
    {
        "nome": "Natus Vincere", "forca": 92,
        "jogadores": [
            {"nome": "b1t",     "role": "Rifler", "estilo": "rifle técnico"},
            {"nome": "iM",      "role": "IGL",    "estilo": "caller criativo"},
            {"nome": "w0nderful","role":"AWPer", "estilo": "awper rápido"},
            {"nome": "makazze",      "role": "Entry",  "estilo": "entry perigoso"},
            {"nome": "Aleksib", "role": "IGL",    "estilo": "estratégia limpa"},
        ]
    },
    {
        "nome": "MOUZ", "forca": 93,
        "jogadores": [
            {"nome": "torzsi",  "role": "AWPer",  "estilo": "awper húngaro"},
            {"nome": "xertioN", "role": "Rifler", "estilo": "fragpower intenso"},
            {"nome": "siuhy",   "role": "IGL",    "estilo": "IGL jovem promissor"},
            {"nome": "dexter",  "role": "Support","estilo": "suporte tático"},
            {"nome": "jimpphat","role": "Entry",  "estilo": "entry nórdico"},
        ]
    },
    {
        "nome": "FURIA", "forca": 92,
        "jogadores": [
            {"nome": "yuurih",  "role": "Rifler", "estilo": "rifle brasileiro elite"},
            {"nome": "KSCERATO","role": "Rifler", "estilo": "mecânica top-5 mundial"},
            {"nome": "molodoy",    "role": "AWPer",  "estilo": "awper estrela"},
            {"nome": "yekindar",    "role": "Entry",  "estilo": "segunda entrada perigosa"},
            {"nome": "Fallen",  "role": "IGL",    "estilo": "IGL lendário"},
        ]
    },
    {
        "nome": "paiN Gaming", "forca": 88,
        "jogadores": [
            {"nome": "biguzera","role": "IGL",    "estilo": "IGL cerebral"},
            {"nome": "nqz", "role": "AWPer",  "estilo": "awper clutch"},
            {"nome": "snow", "role": "Entry",  "estilo": "entry veterano"},
            {"nome": "piriajr","role": "Rifler", "estilo": "rifle constante"},
            {"nome": "v$m",  "role": "Rifler", "estilo": "rifle agressivo"},
        ]
    },
    {
        "nome": "Legacy", "forca": 89,
        "jogadores": [
            {"nome": "dumau",   "role": "Rifler", "estilo": "rifle técnico"},
            {"nome": "saadzin",   "role": "AWPer","estilo": "awper brasileiro"},
            {"nome": "latto",   "role": "Support",  "estilo": "suporte consistente"},
            {"nome": "n1ssim","role":"Rifler", "estilo": "lurker decisivo"},
            {"nome": "arT", "role": "IGL",    "estilo": "IGL experiente"},
        ]
    },
    {
        "nome": "MIBR", "forca": 83,
        "jogadores": [
            {"nome": "LNZ",  "role": "IGL",    "estilo": "IGL moderno"},
            {"nome": "brnz4n",   "role": "Rifler", "estilo": "rifler rápido"},
            {"nome": "venomzera",    "role": "Entry",  "estilo": "entry jovem"},
            {"nome": "insani",     "role": "Rifler", "estilo": "rifler explosivo"},
            {"nome": "kl1m",   "role": "AWPer",  "estilo": "awper russo"},
        ]
    },
    {
        "nome": "Astralis", "forca": 86,
        "jogadores": [
            {"nome": "phzy",  "role": "AWPer",  "estilo": "awper agressivo"},
            {"nome": "HooXi",  "role": "IGL",    "estilo": "IGL tático"},
            {"nome": "jabbi", "role": "Entry",  "estilo": "entry agressivo"},
            {"nome": "Staehr",   "role": "Support","estilo": "clutcher"},
            {"nome": "ryu",  "role": "Rifler",    "estilo": "rifler raçudo"},
        ]
    },
    {
        "nome": "Imperial", "forca": 82,
        "jogadores": [
            {"nome": "chelo",     "role": "Rifler", "estilo": "rifle veterano"},
            {"nome": "VINI",    "role": "IGL",  "estilo": "IGL brasileiro"},
            {"nome": "levi",    "role": "AWPer",  "estilo": "awper raçudo"},
            {"nome": "decenty",    "role": "Support","estilo": "suporte consistente"},
            {"nome": "noway",   "role": "Rifler", "estilo": "rifle moderno"},
        ]
    },
]

# ====================== NARRAÇÃO DE LANCES ======================
NARRACAO_VITORIA = [
    "{player} ({role}) domina o bombsite com {kills} frags!",
    "Clutch insano de {player}! O {role} salva o round!",
    "{player} fecha o mapa com {kills} kills e performance de {role} elite!",
    "O {role} {player} é imparável! Time adversário sem resposta.",
    "{player} lidera com {kills} eliminações — melhor {role} da partida.",
]

NARRACAO_DERROTA = [
    "Adversário domina — {player} termina com {kills} frags mas não é suficiente.",
    "Time pressiona mas {player} ({role}) fica isolado no clutch. Derrota.",
    "Erros nos rounds finals custam caro. {player} termina com {kills} kills.",
    "Round eco falha. Mesmo {kills} frags de {player} não seguram.",
]

# ====================== PRIZE MONEY ======================
PRIZE_MONEY = {
    "CAMPEÃO":                     500000,
    "Eliminado nas FINAL.":        200000,
    "Eliminado nas Semifinal.":    100000,
    "Eliminado nas Quartas de Final.": 50000,
    "Eliminado na fase inicial":    10000,
}

# ====================== SISTEMA DE RANKING HLTV ======================
RANKING_PONTOS = {
    "CAMPEÃO":                     500,
    "Eliminado nas FINAL.":        300,
    "Eliminado nas Semifinal.":    150,
    "Eliminado nas Quartas de Final.": 75,
    "Eliminado na fase inicial":    20,
}

# ====================== TORNEIOS OFICIAIS ======================
TOURNAMENTS = [
    {
        "nome": "IEM Katowice 2026",
        "formato": "suíço",
        "descricao": "Swiss Stage (BO3) + Playoffs",
        "fases_iniciais": 5,
        "vitorias_para_playoffs": 3,
        "prize_pool": "$1.000.000",
    },
    {
        "nome": "BLAST Premier Spring Final 2026",
        "formato": "grupos",
        "descricao": "Fase de Grupos (BO3) + Playoffs",
        "fases_iniciais": 3,
        "vitorias_para_playoffs": 2,
        "prize_pool": "$425.000",
    },
    {
        "nome": "IEM Cologne 2026",
        "formato": "suíço",
        "descricao": "Swiss Stage + Playoffs (grande prêmio)",
        "fases_iniciais": 5,
        "vitorias_para_playoffs": 3,
        "prize_pool": "$1.000.000",
    },
    {
        "nome": "ESL Pro League Season 21",
        "formato": "grupos",
        "descricao": "Fase de Grupos + Playoffs",
        "fases_iniciais": 4,
        "vitorias_para_playoffs": 3,
        "prize_pool": "$750.000",
    },
]