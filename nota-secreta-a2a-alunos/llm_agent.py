from __future__ import annotations

"""Agente estratégico para o jogo Nota Secreta.

Usa LLM no núcleo semântico de todas as decisões, com fallbacks heurísticos
para robustez contra timeouts e respostas mal formatadas.
"""

import argparse
import logging
import random
from typing import Any, Dict, List

from base_agent import BaseAgent
from fasta2a import A2AApp, tool

LOGGER = logging.getLogger(__name__)

app = A2AApp(name="LLMAgent")


class LLMAgent(BaseAgent):
    def __init__(self, name: str, llm_url: str):
        super().__init__(name=name, llm_url=llm_url, request_timeout=60.0)

    @tool()
    async def receive_hand(self, hand: List[Dict[str, Any]]) -> Dict[str, Any]:
        self.hand = list(hand)
        LOGGER.info(f"[{self.name}] Recebeu mão com {len(self.hand)} cartas: {[c['title'] for c in self.hand]}")
        return {"status": "ok", "hand_size": len(self.hand)}

    @tool()
    async def choose_card(self) -> Dict[str, Any]:
        if not self.hand:
            raise RuntimeError("Hand is empty")

        # Tenta usar LLM para escolher a melhor carta para ser narrador
        cards_str = "\n".join(
            f"{i}: {song['title']} - {song['lyrics'][:120]}"
            for i, song in enumerate(self.hand)
        )
        prompt = (
            "Você é um jogador de Dixit. Precisa escolher qual carta da sua mão "
            "será a melhor para ser o narrador.\n"
            "A melhor carta é aquela que permite criar uma dica curta e criativa "
            "(max 6 palavras) que faça alguns outros jogadores acertarem, "
            "mas não todos.\n\n"
            f"Suas cartas:\n{cards_str}\n\n"
            "Analise cada carta e retorne APENAS o número da carta escolhida (0-3).\n"
            "Escolha:"
        )

        raw = await self.llm_generate(prompt, max_tokens=10, temperature=0.3, stop=["\n"])
        choice = self._parse_song_choice(raw.strip(), len(self.hand))

        if choice is None or choice < 0 or choice >= len(self.hand):
            LOGGER.warning(f"[{self.name}] LLM retornou escolha inválida: '{raw}', usando fallback")
            scores = [self._optimality_score(song) for song in self.hand]
            choice = max(range(len(scores)), key=lambda i: scores[i])

        chosen = self.hand[choice]
        LOGGER.info(f"[{self.name}] Narrador escolheu: {chosen['title']}")
        return {"chosen_card": chosen}

    @tool()
    async def send_clue(self, lyrics: str, max_words: int = 6) -> Dict[str, Any]:
        short_lyrics = " ".join(lyrics.split()[:80])

        prompt = (
            "Crie uma dica curta e criativa para um jogo de associacao.\n"
            f"Limite: maximo {max_words} palavras.\n"
            "A dica deve capturar o tema, sentimento ou essencia da musica, "
            "sem citar palavras literais da letra.\n"
            "Responda APENAS com a dica, sem explicacoes.\n\n"
            f"Letra da musica:\n{short_lyrics}\n\n"
            "Dica:"
        )

        raw = await self.llm_generate(prompt, max_tokens=20, temperature=0.8, stop=["\n\n", "###"])

        clue = self._sanitize_clue(raw.strip(), max_words=max_words, lyrics=lyrics)

        if not clue:
            LOGGER.warning(f"[{self.name}] Dica vazia apos sanitizacao, usando fallback")
            clue = self._fallback_clue_from_lyrics(lyrics, max_words=max_words)

        LOGGER.info(f"[{self.name}] Dica gerada: '{clue}'")
        return {"clue": clue}

    @tool()
    async def select_card_by_clue(self, clue: str) -> Dict[str, Any]:
        if not self.hand:
            raise RuntimeError("Hand is empty")

        cards_str = "\n".join(
            f"{i}: {song['title']} - {song['lyrics'][:120]}"
            for i, song in enumerate(self.hand)
        )
        prompt = (
            "Voce esta jogando Dixit. O narrador deu uma dica.\n"
            "Escolha qual carta da SUA mao melhor combina com a dica.\n"
            "Responda APENAS com o numero da carta (0-3).\n\n"
            f"Dica: \"{clue}\"\n\n"
            f"Suas cartas:\n{cards_str}\n\n"
            "Carta que MELHOR combina com a dica (numero):"
        )

        raw = await self.llm_generate(prompt, max_tokens=10, temperature=0.2, stop=["\n"])
        choice = self._parse_song_choice(raw.strip(), len(self.hand))

        if choice is None or choice < 0 or choice >= len(self.hand):
            LOGGER.warning(f"[{self.name}] LLM retornou escolha invalida: '{raw}', usando fallback")
            scores = [self._score_song_for_clue(song, clue) for song in self.hand]
            best_score = max(scores)
            best_indices = [i for i, s in enumerate(scores) if s == best_score]
            choice = random.choice(best_indices)

        chosen = self.hand[choice]
        LOGGER.info(f"[{self.name}] Carta selecionada para dica '{clue}': {chosen['title']}")
        return {"chosen_card": chosen}

    @tool()
    async def vote(self, clue: str, options: List[Dict[str, Any]], my_chosen_card: Dict[str, Any]) -> Dict[str, Any]:
        my_idx = next(i for i, option in enumerate(options) if option["id"] == my_chosen_card["id"])

        opts_str = "\n".join(
            f"{i}: {option['title']} - {option['lyrics'][:100]}"
            for i, option in enumerate(options)
        )
        prompt = (
            "Voce esta jogando Dixit. O narrador deu uma dica.\n"
            "Abaixo estao as 6 cartas jogadas nesta rodada (incluindo a sua).\n"
            "A carta do narrador esta entre elas.\n"
            "Escolha as DUAS cartas que tem MAIS chance de serem a carta do narrador.\n"
            "Responda APENAS com os dois numeros, separados por virgula (ex: 2, 5).\n"
            "Nao escolha sua propria carta (indice {my_idx}).\n\n"
            f"Dica: \"{clue}\"\n\n"
            f"Cartas:\n{opts_str}\n\n"
            "Meus 2 votos (numeros separados por virgula):"
        )

        raw = await self.llm_generate(prompt, max_tokens=10, temperature=0.2, stop=["\n"])
        LOGGER.info(f"[{self.name}] Voto LLM raw: '{raw}'")

        votes: List[int] = []
        import re
        nums = [int(x) for x in re.findall(r"\d+", raw)]
        for n in nums:
            if 0 <= n < len(options) and n != my_idx and n not in votes:
                votes.append(n)
            if len(votes) == 2:
                break

        if len(votes) < 2:
            LOGGER.warning(f"[{self.name}] Votos insuficientes do LLM, usando fallback")
            scored = []
            for idx, option in enumerate(options):
                if idx == my_idx:
                    continue
                score = self._score_song_for_clue(option, clue)
                scored.append((score, idx))
            scored.sort(reverse=True)
            for _, idx in scored:
                if idx not in votes:
                    votes.append(idx)
                if len(votes) == 2:
                    break

        if len(votes) < 2:
            for idx in range(len(options)):
                if idx != my_idx and idx not in votes:
                    votes.append(idx)
                if len(votes) == 2:
                    break

        LOGGER.info(f"[{self.name}] Votos finais: {votes}")
        return {"votes": votes[:2]}

    def _parse_song_choice(self, response: str, n_options: int) -> int | None:
        nums = [int(x) for x in __import__('re').findall(r"\d+", response)]
        for n in nums:
            if 0 <= n < n_options:
                return n
        return None


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("game_master_url")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--llm-url", default="http://127.0.0.1:9000")
    parser.add_argument("--name", default=None)
    args = parser.parse_args()

    agent = LLMAgent(name=args.name or f"LLMAgent_{args.port}", llm_url=args.llm_url)
    app.register(agent)
    app.run(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
