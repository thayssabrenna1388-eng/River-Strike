# River Strike

Jogo arcade vertical inspirado nos clássicos de navegação pelo rio. O rio rola de cima para baixo na tela, enquanto a aeronave do jogador permanece na parte inferior e se movimenta para os lados.

## Requisitos

- Python 3.10 ou superior
- Windows, Linux ou macOS

## Instalação

Abra o terminal nesta pasta e execute:

```bash
python -m pip install -r requirements.txt
```

## Executar

```bash
python main.py
```

## Testar a lógica

```bash
python -m pytest -q
```

## Controles

- Setas esquerda e direita: mover a aeronave
- Espaço: disparar
- P: pausar ou continuar
- Enter: iniciar ou reiniciar
- Esc: voltar ao menu

## Estrutura

- `main.py`: interface Flet Canvas e ciclo do jogo
- `logica.py`: pontuação, combustível, vidas, colisões e recordes
- `test_logica.py`: testes automatizados
- `recordes.json`: cinco melhores pontuações
- `requirements.txt`: dependências
