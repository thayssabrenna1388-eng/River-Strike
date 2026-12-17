from logica import Jogo, salvar_recorde, carregar_recordes


def test_combustivel():
    jogo = Jogo()
    jogo.combustivel = 50
    jogo.pegar_combustivel()
    assert jogo.combustivel == 90
    assert jogo.pontos == 50


def test_pontos():
    jogo = Jogo()
    jogo.acertar_alvo("navio")
    assert jogo.pontos == 150


def test_colisao():
    assert Jogo.colidiu(100, 100, 110, 110) is True
    assert Jogo.colidiu(100, 100, 200, 200) is False


def test_perder_vidas_encerra_jogo():
    jogo = Jogo()
    jogo.perder_vida()
    jogo.perder_vida()
    jogo.perder_vida()
    assert jogo.vidas == 0
    assert jogo.jogando is False


def test_dificuldade_sobe_a_cada_mil_pontos():
    jogo = Jogo()
    for _ in range(10):
        jogo.acertar_alvo("helicoptero")
    assert jogo.velocidade == 3.5


def test_recordes_top_5(tmp_path):
    arquivo = tmp_path / "recordes.json"
    for pontos in [100, 500, 300, 900, 200, 800]:
        salvar_recorde("Jogador", pontos, arquivo)
    recordes = carregar_recordes(arquivo)
    assert len(recordes) == 5
    assert recordes[0]["pontos"] == 900
    assert recordes[-1]["pontos"] == 200
