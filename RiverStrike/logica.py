"""Regras centrais do River Strike, independentes da interface."""

import json
from pathlib import Path


class Jogo:
    def __init__(self):
        self.pontos = 0
        self.combustivel = 100.0
        self.vidas = 3
        self.velocidade = 3.0
        self.jogando = True
        self._proximo_nivel = 1000

    def gastar_combustivel(self, quantidade=0.2):
        if not self.jogando:
            return
        self.combustivel = max(0.0, self.combustivel - quantidade)
        if self.combustivel <= 0:
            self.perder_vida()

    def pegar_combustivel(self):
        if self.jogando:
            self.combustivel = min(100.0, self.combustivel + 40.0)
            self.pontos += 50
            self._atualizar_dificuldade()

    def acertar_alvo(self, tipo):
        valores = {"helicoptero": 100, "navio": 150, "ponte": 200}
        if self.jogando:
            self.pontos += valores.get(tipo, 50)
            self._atualizar_dificuldade()

    def _atualizar_dificuldade(self):
        while self.pontos >= self._proximo_nivel:
            self.velocidade += 0.5
            self._proximo_nivel += 1000

    def perder_vida(self):
        if self.vidas <= 0:
            return
        self.vidas -= 1
        self.combustivel = 100.0
        if self.vidas <= 0:
            self.jogando = False

    @staticmethod
    def colidiu(x1, y1, x2, y2, tamanho=30):
        return abs(x1 - x2) < tamanho and abs(y1 - y2) < tamanho


def carregar_recordes(arquivo="recordes.json"):
    caminho = Path(arquivo)
    if not caminho.exists():
        return []
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    if not isinstance(dados, list):
        return []
    validos = [r for r in dados if isinstance(r, dict) and isinstance(r.get("pontos"), int)]
    return sorted(validos, key=lambda r: r["pontos"], reverse=True)[:5]


def salvar_recorde(nome, pontos, arquivo="recordes.json"):
    recordes = carregar_recordes(arquivo)
    recordes.append({"nome": str(nome).strip()[:20] or "Jogador", "pontos": max(0, int(pontos))})
    recordes.sort(key=lambda r: r["pontos"], reverse=True)
    recordes = recordes[:5]
    Path(arquivo).write_text(json.dumps(recordes, ensure_ascii=False, indent=2), encoding="utf-8")
    return recordes
