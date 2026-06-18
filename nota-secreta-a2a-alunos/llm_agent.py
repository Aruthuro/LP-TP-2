from __future__ import annotations

"""Agente estratégico para o jogo Nota Secreta.

Usa LLM no núcleo semântico de todas as decisões, com fallbacks heurísticos
para robustez contra timeouts e respostas mal formatadas.

Estratégia:
  - choose_card: LLM pontua cada carta individualmente por potencial de ambiguidade
  - send_clue: dica no ponto ideal (goldilocks) — específica mas não óbvia
  - select_card_by_clue: "qual carta o narrador provavelmente escolheu?"
  - vote: duas etapas — elimina cartas impossíveis, depois ranqueia
"""

import argparse
import logging
import random
import re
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

        scores: List[float] = []
        for i, song in enumerate(self.hand):
            score = await self._rate_card_ambiguity(song, i)
            scores.append(score)

        best_score = max(scores)
        best_indices = [i for i, s in enumerate(scores) if s == best_score]
        choice = random.choice(best_indices)

        chosen = self.hand[choice]
        LOGGER.info(f"[{self.name}] Narrador escolheu: {chosen['title']} (score={scores[choice]:.2f})")
        return {"chosen_card": chosen}

    async def _rate_card_ambiguity(self, song: Dict[str, Any], idx: int) -> float:
        lyrics_preview = " ".join(song.get("lyrics", "").split()[:60])
        prompt = (
            "Você é um especialista em Dixit. Preciso que avalie uma carta para usar como narrador.\n"
            "A melhor carta é aquela que permite criar uma dica de até 6 palavras que:\n"
            "  - seja específica o suficiente para que 1 a 3 jogadores acertem\n"
            "  - seja vaga o suficiente para que os outros errem\n"
            "  - NÃO seja tão óbvia que todos acertem (0 pontos)\n"
            "  - NÃO seja tão abstrata que ninguém acerte (0 pontos)\n\n"
            f"Carta {idx}: \"{song['title']}\"\n"
            f"Letra: {lyrics_preview}\n\n"
            "Responda APENAS com um número de 0 a 10, onde:\n"
            "  0 = péssima para ser narrador\n"
            "  10 = excelente (permite dica no ponto ideal)\n"
            "Nota:"
        )

        raw = await self.llm_generate(prompt, max_tokens=5, temperature=0.3, stop=["\n"])
        try:
            score = float(raw.strip())
        except ValueError:
            nums = re.findall(r"[-+]?\d*\.?\d+", raw)
            if nums:
                score = float(nums[0])
            else:
                LOGGER.warning(f"[{self.name}] Nota inválida da LLM para carta {idx}: '{raw}', usando fallback")
                score = self._optimality_score(song)

        return max(0.0, min(10.0, score))

    @tool()
    async def send_clue(self, lyrics: str, max_words: int = 6) -> Dict[str, Any]:
        short_lyrics = " ".join(lyrics.split()[:60])

        prompt = (
            "Crie uma dica curta para um jogo de associacao de musicas.\n"
            f"Limite: maximo {max_words} palavras.\n\n"
            "A dica deve estar no ponto ideal:\n"
            "  - específica o suficiente para capturar a essencia da musica\n"
            "  - vaga o suficiente para enganar alguns jogadores\n"
            "  - NÃO use palavras do titulo da musica\n"
            "  - NÃO copie trechos da letra\n"
            "  - seja criativa e use metaforas ou sentimentos\n\n"
            f"Letra da musica:\n{short_lyrics}\n\n"
            "Dica (apenas a dica, sem explicacoes):"
        )

        raw = await self.llm_generate(prompt, max_tokens=20, temperature=0.5, stop=["\n\n", "###"])

        clue = self._sanitize_clue(raw.strip(), max_words=max_words, lyrics=lyrics)

        if not clue or len(clue.split()) < 2:
            LOGGER.warning(f"[{self.name}] Dica invalida apos sanitizacao, usando fallback")
            clue = self._fallback_clue_from_lyrics(lyrics, max_words=max_words)

        LOGGER.info(f"[{self.name}] Dica gerada: '{clue}'")
        return {"clue": clue}

    @tool()
    async def select_card_by_clue(self, clue: str) -> Dict[str, Any]:
        if not self.hand:
            raise RuntimeError("Hand is empty")

        cards_str = "\n".join(
            f"{i}: \"{song['title']}\" - {song['lyrics'][:100]}"
            for i, song in enumerate(self.hand)
        )

        prompt = (
            "Voce esta jogando Dixit. O narrador deu uma dica.\n"
            "Das 4 cartas na SUA mao, qual delas o narrador ESCOLHEU como a melhor "
            "representacao para essa dica?\n"
            "Pense: a dica foi feita para descrever UMA musica especifica.\n"
            "Responda APENAS com o numero da carta (0-3).\n\n"
            f"Dica: \"{clue}\"\n\n"
            f"Suas cartas:\n{cards_str}\n\n"
            "Carta que o narrador escolheu (numero):"
        )

        raw = await self.llm_generate(prompt, max_tokens=10, temperature=0.2, stop=["\n"])
        choice = self._parse_song_choice(raw.strip(), len(self.hand))

        if choice is None or choice < 0 or choice >= len(self.hand):
            LOGGER.warning(f"[{self.name}] LLM escolha invalida: '{raw}', usando fallback")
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
            f"{i}: \"{option['title']}\" - {option['lyrics'][:80]}"
            for i, option in enumerate(options)
        )

        prompt = (
            "Voce esta jogando Dixit. O narrador deu uma dica.\n"
            "Abaixo estao as 6 cartas jogadas nesta rodada (incluindo a sua).\n"
            "PRIMEIRO: elimine as cartas que claramente NAO combinam com a dica.\n"
            "DEPOIS: das cartas restantes, escolha as DUAS com MAIS chance de serem a carta do narrador.\n\n"
            f"Dica: \"{clue}\"\n\n"
            f"Cartas:\n{opts_str}\n\n"
            "Responda APENAS com os numeros das 2 cartas, separados por virgula (ex: 2,5).\n"
            f"Nao escolha sua propria carta (indice {my_idx}).\n"
            "Votos:"
        )

        raw = await self.llm_generate(prompt, max_tokens=10, temperature=0.2, stop=["\n"])
        LOGGER.info(f"[{self.name}] Voto LLM raw: '{raw}'")

        votes: List[int] = []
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
