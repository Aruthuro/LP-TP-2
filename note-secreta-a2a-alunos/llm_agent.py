from __future__ import annotations

"""Agente estratégico para o jogo Nota Secreta.

Usa LLM + heurísticas para:
- Escolher a melhor carta para ser narrador
- Gerar dicas criativas (mas não óbvias demais)
- Selecionar carta que melhor combina com a dica
- Votar estrategicamente nas opções apresentadas
"""

import argparse
import logging
from typing import Any, Dict, List

from base_agent import BaseAgent
from fasta2a import A2AApp, tool

LOGGER = logging.getLogger(__name__)
app = A2AApp(name="LLMAgent")


class LLMAgent(BaseAgent):
    def __init__(self, name: str, llm_url: str = "http://127.0.0.1:9000"):
        super().__init__(name=name, llm_url=llm_url)
        self.hand: List[Dict[str, Any]] = []
        self.vote_history: List[int] = []
        self.clue_history: List[str] = []

    @tool()
    async def receive_hand(self, hand: List[Dict[str, Any]]) -> Dict[str, Any]:
        self.hand = list(hand)
        return {"status": "ok", "hand_size": len(self.hand)}

    @tool()
    async def choose_card(self) -> Dict[str, Any]:
        chosen = await self._pick_best_card_for_narrator()
        LOGGER.info("[%s] choose_card: %s", self.name, chosen.get("title"))
        return {"chosen_card": chosen}

    @tool()
    async def send_clue(self, lyrics: str, max_words: int = 6) -> Dict[str, Any]:
        prompt = (
            f"Crie uma dica criativa de NO MÁXIMO {max_words} palavras "
            f"para a seguinte letra de música. A dica deve capturar o tema, "
            f"sentimento ou essência da música, SEM citar palavras literais da letra. "
            f"Seja sugestivo, não óbvio.\n\nLetra:\n{lyrics}\n\n"
            f"Responda APENAS com a dica, sem explicações."
        )
        raw = await self.llm_generate(prompt, max_tokens=30, temperature=0.8)
        clue = self._sanitize_clue(raw, max_words, lyrics)
        self.clue_history.append(clue)
        LOGGER.info("[%s] send_clue: %s", self.name, clue)
        return {"clue": clue}

    @tool()
    async def select_card_by_clue(self, clue: str) -> Dict[str, Any]:
        chosen = await self._pick_card_matching_clue(clue)
        LOGGER.info("[%s] select_card_by_clue (clue=%s): %s", self.name, clue, chosen.get("title"))
        return {"chosen_card": chosen}

    @tool()
    async def vote(self, clue: str, options: List[Dict[str, Any]], my_chosen_card: Dict[str, Any]) -> Dict[str, Any]:
        my_idx = next(i for i, opt in enumerate(options) if opt["id"] == my_chosen_card["id"])
        votes = await self._pick_votes(clue, options, my_idx)
        LOGGER.info("[%s] vote: %s", self.name, votes)
        return {"votes": votes}

    async def _pick_best_card_for_narrator(self) -> Dict[str, Any]:
        best = None
        best_score = -1.0

        for card in self.hand:
            score = self._optimality_score(card)
            prompt = (
                f"De 0 a 10, quão fácil é criar uma dica curta (6 palavras) para "
                f"alguém adivinhar esta música? Considere: a letra tem temas "
                f"distintivos? Não é genérica demais? Não é muito obscura?\n"
                f"Título: {card['title']}\nLetra: {card['lyrics'][:300]}\n"
                f"Responda apenas com um número inteiro de 0 a 10."
            )
            raw = await self.llm_generate(prompt, max_tokens=5, temperature=0.3)
            try:
                llm_score = float(raw.strip())
                if 0 <= llm_score <= 10:
                    score = score * 0.4 + (llm_score / 10.0) * 0.6
            except ValueError:
                pass

            if score > best_score:
                best_score = score
                best = card

        return best or self.hand[0]

    async def _pick_card_matching_clue(self, clue: str) -> Dict[str, Any]:
        if len(self.hand) == 1:
            return self.hand[0]

        cards_brief = "\n".join(
            f"{i}: Título={c['title']} | {', '.join(self._song_keywords(c, limit=8))}"
            for i, c in enumerate(self.hand)
        )

        prompt = (
            f"Dada a dica: \"{clue}\"\n\n"
            f"Qual destas músicas combina MELHOR com a dica?\n{cards_brief}\n\n"
            f"Responda APENAS com o número da música escolhida."
        )

        raw = await self.llm_generate(prompt, max_tokens=5, temperature=0.2)
        idx = self._parse_option_from_text(raw, len(self.hand))

        if idx is not None and 0 <= idx < len(self.hand):
            return self.hand[idx]

        scores = [(self._score_song_for_clue(c, clue), i) for i, c in enumerate(self.hand)]
        scores.sort(reverse=True)
        return self.hand[scores[0][1]]

    async def _pick_votes(self, clue: str, options: List[Dict[str, Any]], my_idx: int) -> List[int]:
        if len(options) <= 2:
            return [i for i in range(len(options)) if i != my_idx]

        opts_brief = "\n".join(
            f"{i}: Título={opt['title']} | {', '.join(self._song_keywords(opt, limit=6))}"
            for i, opt in enumerate(options)
        )

        prompt = (
            f"Dica do narrador: \"{clue}\"\n\n"
            f"Opções:\n{opts_brief}\n\n"
            f"Qual(is) opção(ões) foi a ESCOLHIDA PELO NARRADOR? "
            f"Responda com os números das 2 opções mais prováveis, "
            f"separadas por vírgula (ex: 2,4)."
        )

        raw = await self.llm_generate(prompt, max_tokens=10, temperature=0.2)
        nums = [int(x) for x in raw.replace(",", " ").split() if x.isdigit()]
        valid = [n for n in nums if 0 <= n < len(options) and n != my_idx]
        valid = list(dict.fromkeys(valid))

        if len(valid) >= 2:
            return valid[:2]

        scores = []
        for i, opt in enumerate(options):
            if i == my_idx:
                continue
            s = self._score_song_for_clue(opt, clue)
            if any(w in opt.get("title", "").lower() for w in self._extract_keywords(clue)):
                s += 1.0
            scores.append((s, i))

        scores.sort(reverse=True)
        result = [idx for _, idx in scores[:2]]
        return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("game_master_url")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--llm-url", default="http://127.0.0.1:9000")
    parser.add_argument("--name", default=None)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)
    agent = LLMAgent(name=args.name or f"LLMAgent_{args.port}", llm_url=args.llm_url)
    app.register(agent)
    app.run(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
