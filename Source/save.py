import os
import json

SAVE_FILE = "savegame.json"

def salvar_jogo(
    time_jogador,
    orcamento,
    moral,
    ranking_pontos,
    historico_partidas,
    historico_torneios,
    hltv_entries=None,  # 👈 ADICIONE ISSO
    mes_atual=1,
    nome_time="Seu time",
    temporada_atual=1,
    evento_atual=0,
    career=None,
):
    data = {
        "time_jogador": time_jogador,
        "orcamento": orcamento,
        "moral": moral,
        "ranking_pontos": ranking_pontos,
        "historico_partidas": historico_partidas,
        "historico_torneios": historico_torneios,
        "hltv_entries": hltv_entries or [],  # 👈 ESSENCIAL
        "mes_atual": mes_atual,
        "nome_time": nome_time,
        "temporada_atual": temporada_atual,
        "evento_atual": evento_atual,
        "career": career,
    }

    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    print("💾 Jogo salvo com sucesso!")


def carregar_jogo():
    if not os.path.exists(SAVE_FILE):
        return None

    with open(SAVE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def deletar_save():
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)
        print("🗑️ Save deletado com sucesso!")