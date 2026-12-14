import asyncio

import pygame  # noqa: F401  (a versão web precisa do import aqui para carregar o pygame-ce)

from cristalume.jogo import Jogo

if __name__ == "__main__":
    asyncio.run(Jogo().executar())
