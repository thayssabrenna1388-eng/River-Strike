"""Interface gráfica vertical do River Strike usando Flet Canvas."""

import asyncio
import random
from pathlib import Path

import flet as ft
import flet.canvas as cv

from logica import Jogo, carregar_recordes, salvar_recorde

LARGURA = 400
ALTURA = 520
RIO_ESQ = 70
RIO_DIR = 330


async def main(page: ft.Page):
    page.title = "River Strike"
    page.bgcolor = "#101827"
    page.padding = 12
    page.window.width = 460
    page.window.height = 790
    page.window.min_width = 430
    page.window.min_height = 700
    page.theme_mode = ft.ThemeMode.DARK

    jogo = Jogo()
    estado = {
        "tela": "menu",
        "x": 183.0,
        "tiros": [],
        "inimigos": [],
        "fuels": [],
        "faixa": 0.0,
        "recorde_salvo": False,
    }

    titulo = ft.Text("RIVER STRIKE", size=32, weight=ft.FontWeight.BOLD, color="#F9D648")
    subtitulo = ft.Text("SOBREVIVA À CORRENTEZA", size=11, color="#91A4B7")
    hud = ft.Text("", size=14, color="#FFFFFF", weight=ft.FontWeight.BOLD)
    mensagem = ft.Text("Navegue pelo rio, desvie das margens e recolha combustível.", size=14, color="#DCE6F2", text_align=ft.TextAlign.CENTER)
    canvas = cv.Canvas(width=LARGURA, height=ALTURA, shapes=[])

    def texto_canvas(x, y, texto, tamanho=12, cor="#FFFFFF"):
        return cv.Text(x, y, texto, style=ft.TextStyle(size=tamanho, color=cor, weight=ft.FontWeight.BOLD))

    def desenhar():
        formas = [
            cv.Rect(0, 0, LARGURA, ALTURA, paint=ft.Paint(color="#122033")),
            cv.Rect(0, 0, RIO_ESQ, ALTURA, paint=ft.Paint(color="#276749")),
            cv.Rect(RIO_DIR, 0, LARGURA - RIO_DIR, ALTURA, paint=ft.Paint(color="#276749")),
            cv.Rect(RIO_ESQ, 0, RIO_DIR - RIO_ESQ, ALTURA, paint=ft.Paint(color="#1677A8")),
        ]

        # Pequenas marcas nas margens dão sensação de movimento vertical.
        for y in range(-40, ALTURA + 40, 55):
            deslocamento = int((y + estado["faixa"]) % (ALTURA + 55))
            formas.append(cv.Rect(18, deslocamento, 28, 4, paint=ft.Paint(color="#4D9566")))
            formas.append(cv.Rect(352, deslocamento, 28, 4, paint=ft.Paint(color="#4D9566")))

        # Linhas centrais pontilhadas indicam o curso do rio.
        for y in range(-30, ALTURA, 75):
            deslocamento = int((y + estado["faixa"]) % (ALTURA + 75))
            formas.append(cv.Rect(198, deslocamento, 4, 28, paint=ft.Paint(color="#75C9E8")))

        for fuel in estado["fuels"]:
            formas.append(cv.Rect(fuel[0], fuel[1], 38, 34, paint=ft.Paint(color="#D94B4B")))
            formas.append(texto_canvas(fuel[0] + 3, fuel[1] + 10, "FUEL", 10))

        for inimigo in estado["inimigos"]:
            cor = "#F08A35" if inimigo[2] == "helicoptero" else "#B8C5D6"
            formas.append(cv.Rect(inimigo[0], inimigo[1], 42, 25, paint=ft.Paint(color=cor)))
            formas.append(cv.Rect(inimigo[0] + 13, inimigo[1] + 7, 16, 11, paint=ft.Paint(color="#263548")))

        for tiro in estado["tiros"]:
            formas.append(cv.Rect(tiro[0], tiro[1], 5, 15, paint=ft.Paint(color="#FFE66D")))

        # Aeronave do jogador: corpo e asas em formas simples de pixel art.
        x = estado["x"]
        formas.extend([
            cv.Rect(x + 12, 444, 16, 42, paint=ft.Paint(color="#F9D648")),
            cv.Rect(x, 459, 40, 11, paint=ft.Paint(color="#F9D648")),
            cv.Rect(x + 15, 438, 10, 12, paint=ft.Paint(color="#FFFFFF")),
            cv.Rect(x + 16, 478, 8, 8, paint=ft.Paint(color="#D97706")),
        ])

        canvas.shapes = formas
        hud.value = f"PONTOS: {jogo.pontos:05d}     FUEL: {int(jogo.combustivel):03d}%     VIDAS: {jogo.vidas}"

    def reiniciar():
        nonlocal jogo
        jogo = Jogo()
        estado.update({
            "tela": "jogando", "x": 183.0, "tiros": [], "inimigos": [],
            "fuels": [], "faixa": 0.0, "recorde_salvo": False,
        })
        mensagem.value = "Use as setas para pilotar. Espaço dispara. P pausa."
        desenhar()
        page.update()

    def mostrar_recordes():
        recordes = carregar_recordes()
        linhas = [f"{i + 1}. {r['nome']}  |  {r['pontos']}" for i, r in enumerate(recordes)]
        mensagem.value = "RECORDES\n" + ("\n".join(linhas) if linhas else "Nenhum recorde registrado ainda.")
        page.update()

    def finalizar():
        estado["tela"] = "gameover"
        if not estado["recorde_salvo"]:
            salvar_recorde("Jogador", jogo.pontos)
            estado["recorde_salvo"] = True
        recordes = carregar_recordes()
        linhas = [f"{i + 1}. {r['nome']}  |  {r['pontos']}" for i, r in enumerate(recordes)]
        mensagem.value = "FIM DE JOGO\n" + f"Pontuação: {jogo.pontos}\n\n" + "RECORDES\n" + "\n".join(linhas)

    def teclado(e: ft.KeyboardEvent):
        tecla = (e.key or "").lower()
        if tecla in ("arrow left", "left") and estado["tela"] == "jogando":
            estado["x"] = max(RIO_ESQ + 2, estado["x"] - 18)
        elif tecla in ("arrow right", "right") and estado["tela"] == "jogando":
            estado["x"] = min(RIO_DIR - 42, estado["x"] + 18)
        elif tecla in (" ", "space") and estado["tela"] == "jogando":
            estado["tiros"].append([estado["x"] + 18, 438])
        elif tecla == "p":
            if estado["tela"] == "jogando":
                estado["tela"] = "pausa"
                mensagem.value = "PAUSADO\nPressione P para continuar."
            elif estado["tela"] == "pausa":
                estado["tela"] = "jogando"
                mensagem.value = ""
        elif tecla == "enter" and estado["tela"] in ("menu", "gameover"):
            reiniciar()
        elif tecla == "escape":
            estado["tela"] = "menu"
            mensagem.value = "Navegue pelo rio, desvie das margens e recolha combustível."
        desenhar()
        page.update()

    async def loop():
        while True:
            await asyncio.sleep(0.05)
            if estado["tela"] != "jogando":
                continue

            jogo.gastar_combustivel()
            estado["faixa"] = (estado["faixa"] + jogo.velocidade) % (ALTURA + 75)

            if random.random() < 0.025:
                tipo = random.choice(["helicoptero", "navio"])
                estado["inimigos"].append([random.randint(RIO_ESQ + 8, RIO_DIR - 50), -30, tipo])
            if random.random() < 0.006:
                estado["fuels"].append([random.randint(RIO_ESQ + 8, RIO_DIR - 48), -40])

            for lista in (estado["inimigos"], estado["fuels"]):
                for item in lista:
                    item[1] += jogo.velocidade

            for tiro in estado["tiros"]:
                tiro[1] -= 12

            for tiro in estado["tiros"][:]:
                acertou = False
                for inimigo in estado["inimigos"][:]:
                    if jogo.colidiu(tiro[0], tiro[1], inimigo[0] + 21, inimigo[1] + 12, 24):
                        estado["inimigos"].remove(inimigo)
                        estado["tiros"].remove(tiro)
                        jogo.acertar_alvo(inimigo[2])
                        acertou = True
                        break
                if acertou:
                    continue

            for fuel in estado["fuels"][:]:
                if jogo.colidiu(estado["x"] + 20, 465, fuel[0] + 19, fuel[1] + 17, 28):
                    estado["fuels"].remove(fuel)
                    jogo.pegar_combustivel()

            for inimigo in estado["inimigos"][:]:
                if jogo.colidiu(estado["x"] + 20, 465, inimigo[0] + 21, inimigo[1] + 12, 28):
                    estado["inimigos"].remove(inimigo)
                    jogo.perder_vida()

            if estado["x"] <= RIO_ESQ or estado["x"] >= RIO_DIR - 40:
                jogo.perder_vida()
                estado["x"] = 183.0

            estado["inimigos"] = [i for i in estado["inimigos"] if i[1] < ALTURA + 40]
            estado["fuels"] = [f for f in estado["fuels"] if f[1] < ALTURA + 40]
            estado["tiros"] = [t for t in estado["tiros"] if t[1] > -20]

            if not jogo.jogando:
                finalizar()
            desenhar()
            page.update()

    botao_jogar = ft.Button("JOGAR", on_click=lambda e: reiniciar(), bgcolor="#D6AE28", color="#101827")
    botao_recordes = ft.Button("RECORDES", on_click=lambda e: mostrar_recordes())
    botao_menu = ft.Button("MENU", on_click=lambda e: (estado.update({"tela": "menu"}), setattr(mensagem, "value", "Navegue pelo rio, desvie das margens e recolha combustível."), page.update()))

    page.on_keyboard_event = teclado
    page.add(
        ft.Column(
            [
                ft.Column([titulo, subtitulo], spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                hud,
                canvas,
                mensagem,
                ft.Row([botao_jogar, botao_recordes, botao_menu], alignment=ft.MainAxisAlignment.CENTER, wrap=True),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        )
    )
    desenhar()
    page.run_task(loop)


if __name__ == "__main__":
    ft.run(main)
