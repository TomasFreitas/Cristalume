"""Gera a versão web do jogo em build/web (publicada no GitHub Pages).

Uso: pip install pygame-ce pygbag soundfile && python tools/build_web.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

import soundfile

RAIZ = Path(__file__).resolve().parent.parent
TEMP = RAIZ / "build" / "cristalume"
SAIDA = RAIZ / "build" / "web"

# textos e cor do modelo do pygbag -> português e tema do jogo
TROCAS = {
    "Loading, please wait ...": "Carregando...",
    "Ready to start ! Please click/touch page": "Clique para jogar",
    'f"installing {pkg}"': '"Carregando..."',
    "#7f7f7f": "#a6b1ee",
    "</head>": '<link rel="stylesheet" href="carregamento.css?v=3"></head>',
}


def personalizar_carregamento():
    pagina = SAIDA / "index.html"
    html = pagina.read_text(encoding="utf-8")
    for antes, depois in TROCAS.items():
        assert antes in html, f"o modelo do pygbag mudou: {antes!r}"
        html = html.replace(antes, depois)
    pagina.write_text(html, encoding="utf-8")
    for arquivo in (
        RAIZ / "tools" / "web" / "carregamento.css",
        RAIZ / "tools" / "web" / "fundo.png",
        RAIZ / "tools" / "web" / "bordas.png",
        RAIZ / "assets" / "fonte" / "PixelifySans.ttf",
        RAIZ / "assets" / "twiggy" / "Running.png",
    ):
        shutil.copy(arquivo, SAIDA)


def main():
    shutil.rmtree(RAIZ / "build", ignore_errors=True)
    for pasta in ("cristalume", "assets"):
        shutil.copytree(RAIZ / pasta, TEMP / pasta, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(RAIZ / "main.py", TEMP)
    for wav in (TEMP / "assets" / "musica").glob("*.wav"):  # o navegador só toca .ogg
        dados, taxa = soundfile.read(wav)
        soundfile.write(wav.with_suffix(".ogg"), dados, taxa, format="OGG", subtype="VORBIS")
        wav.unlink()
    subprocess.run([sys.executable, "-m", "pygbag", "--build", "--title", "Cristalume", str(TEMP)], check=True)
    shutil.copytree(TEMP / "build" / "web", SAIDA)
    personalizar_carregamento()
    (SAIDA / ".nojekyll").touch()


if __name__ == "__main__":
    main()
