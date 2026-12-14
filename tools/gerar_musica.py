"""Gera as trilhas do jogo (assets/musica/menu.wav e fase.wav).

Ferramenta de desenvolvimento: usa numpy só para sintetizar o áudio.
O jogo em si NÃO precisa de numpy; ele apenas toca os .wav com pygame.mixer.

Uso (na raiz do projeto):
    .venv/bin/python tools/gerar_musica.py
"""
import wave
from pathlib import Path

import numpy as np

TAXA = 22050
DESTINO = Path(__file__).resolve().parent.parent / "assets" / "musica"

# Acordes de cada compasso (C - Am - F - G, repetido): baixo e notas do acorde (MIDI)
BAIXOS = [48, 45, 41, 43] * 2
ACORDES = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)] * 2


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def onda(tipo, freq, t):
    fase = (freq * t) % 1.0
    if tipo == "seno":
        return np.sin(2 * np.pi * fase)
    if tipo == "triangulo":
        return 4 * np.abs(fase - 0.5) - 1
    if tipo == "quadrada":
        return np.where(fase < 0.5, 1.0, -1.0)
    return np.where(fase < 0.25, 1.0, -1.0)  # "pulso": timbre de videogame antigo


def nota(tipo, midi, duracao, decaimento, ataque=0.012):
    t = np.arange(int(TAXA * duracao)) / TAXA
    envelope = np.minimum(1.0, t / ataque) * np.exp(-decaimento * t)
    fim = np.clip((duracao - t) / 0.03, 0, 1)  # evita estalo no fim da nota
    return onda(tipo, hz(midi), t) * envelope * fim


class Faixa:
    """Buffer circular: notas que passam do fim voltam ao começo (loop sem emenda)."""

    def __init__(self, bpm, compassos):
        self.bpm = bpm
        self.batida = 60.0 / bpm
        self.buffer = np.zeros(int(compassos * 4 * self.batida * TAXA))

    def somar(self, batida, sinal, volume):
        inicio = int(batida * self.batida * TAXA)
        indices = (np.arange(len(sinal)) + inicio) % len(self.buffer)
        self.buffer[indices] += sinal * volume

    def eco(self, atraso, ganho):
        self.buffer += ganho * np.roll(self.buffer, int(atraso * TAXA))

    def salvar(self, caminho):
        pico = np.max(np.abs(self.buffer))
        dados = (self.buffer / pico * 0.85 * 32767).astype(np.int16)
        with wave.open(str(caminho), "wb") as arquivo:
            arquivo.setnchannels(1)
            arquivo.setsampwidth(2)
            arquivo.setframerate(TAXA)
            arquivo.writeframes(dados.tobytes())
        print(f"{caminho.name}: {len(dados) / TAXA:.1f} s")


def melodia(faixa, compassos, tipo, volume, decaimento):
    batida = 0.0
    for compasso in compassos:
        for midi, duracao in compasso:
            if midi:
                faixa.somar(batida, nota(tipo, midi, duracao * faixa.batida * 0.95, decaimento), volume)
            batida += duracao


def acompanhamento(faixa, arpejo_tipo, arpejo_vol, passo):
    """Baixo (triângulo) + arpejo do acorde em colcheias."""
    for i in range(8):
        inicio = i * 4
        faixa.somar(inicio, nota("triangulo", BAIXOS[i] - 12, 2 * faixa.batida, 2.0), 0.55)
        faixa.somar(inicio + 2, nota("triangulo", BAIXOS[i] - 12, 2 * faixa.batida, 2.0), 0.45)
        tons = ACORDES[i % 4]
        ordem = [0, 1, 2, 1, 0, 1, 2, 1] if passo == 0.5 else [0, 2, 1, 2]
        for k, indice in enumerate(ordem):
            faixa.somar(inicio + k * passo, nota(arpejo_tipo, tons[indice] + 12, passo * faixa.batida, 5.0), arpejo_vol)


def percussao(faixa):
    rng = np.random.default_rng(1)
    for batida in range(32):
        if batida % 2 == 0:  # bumbo suave
            t = np.arange(int(0.14 * TAXA)) / TAXA
            bumbo = np.sin(2 * np.pi * (50 + 90 * np.exp(-t * 30)) * t) * np.exp(-t * 22)
            faixa.somar(batida, bumbo, 0.5)
        chiado = rng.uniform(-1, 1, int(0.035 * TAXA)) * np.exp(-np.arange(int(0.035 * TAXA)) / TAXA * 120)
        faixa.somar(batida + 0.5, chiado, 0.12)


def faixa_menu():
    faixa = Faixa(bpm=88, compassos=8)
    frase = [
        [(76, 1), (79, 1), (76, .5), (74, .5), (72, 1)],
        [(72, 1), (76, 1), (81, 2)],
        [(81, 1), (79, 1), (77, 1), (76, 1)],
        [(74, 1.5), (71, .5), (67, 2)],
        [(79, 1), (84, 1), (79, .5), (76, .5), (79, 1)],
        [(76, 1), (81, 1), (84, .5), (81, .5), (76, 1)],
        [(77, 1), (81, 1), (79, 1), (77, 1)],
        [(74, 1), (79, 1), (83, 1), (79, 1)],
    ]
    melodia(faixa, frase, "seno", 0.55, 1.6)
    acompanhamento(faixa, "triangulo", 0.22, 1.0)
    faixa.eco(0.34, 0.35)
    return faixa


def faixa_fase():
    faixa = Faixa(bpm=132, compassos=8)
    frase = [
        [(79, .5), (76, .5), (72, .5), (76, .5), (79, 1), (76, 1)],
        [(81, .5), (76, .5), (72, .5), (76, .5), (81, 1), (84, 1)],
        [(81, .5), (77, .5), (72, .5), (77, .5), (81, 1), (77, 1)],
        [(79, .5), (74, .5), (71, .5), (74, .5), (79, 1), (83, 1)],
        [(84, .5), (79, .5), (76, .5), (79, .5), (84, 1), (79, 1)],
        [(81, .5), (84, .5), (88, .5), (84, .5), (81, 2)],
        [(81, .5), (77, .5), (74, .5), (77, .5), (81, .5), (84, .5), (81, 1)],
        [(79, .5), (83, .5), (86, .5), (83, .5), (79, 2)],
    ]
    melodia(faixa, frase, "pulso", 0.32, 3.0)
    acompanhamento(faixa, "quadrada", 0.07, 0.5)
    percussao(faixa)
    faixa.eco(0.23, 0.22)
    return faixa


if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    faixa_menu().salvar(DESTINO / "menu.wav")
    faixa_fase().salvar(DESTINO / "fase.wav")
