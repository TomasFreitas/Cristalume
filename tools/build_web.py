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
    pagina = SAIDA / "index.html"  # sem isto o canvas gera barras de rolagem
    html = pagina.read_text(encoding="utf-8")
    pagina.write_text(html.replace("</head>", "<style>html,body{overflow:hidden}</style></head>", 1), encoding="utf-8")
    (SAIDA / ".nojekyll").touch()


if __name__ == "__main__":
    main()
