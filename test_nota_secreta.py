"""Testes para a Parte III: Nota Secreta - estratégia do agente e lógica de pontuação."""

import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "nota-secreta-a2a-alunos"))


class TestScoringLogic(unittest.TestCase):
    """Testa a lógica de pontuação do jogo (extraída do game_master)."""

    def _option_index_of_agent(self, played_cards, agent_idx):
        return next(item["option"] for item in played_cards if item["agent"] == agent_idx)

    def _apply_scoring(self, narrator_idx, played_cards, votes, simplified=False):
        """Cópia da lógica de _apply_scoring do game_master.py."""
        narrator_option = self._option_index_of_agent(played_cards, narrator_idx)
        received_votes = [0 for _ in played_cards]
        for agent_votes in votes:
            for vote in agent_votes:
                received_votes[vote] += 1

        n_agents = len(votes)
        scorers = [0 for _ in range(n_agents)]
        non_narrator_agents = [idx for idx in range(n_agents) if idx != narrator_idx]
        correct_guessers = [idx for idx in non_narrator_agents if narrator_option in votes[idx]]

        if simplified:
            if len(correct_guessers) == 0 or len(correct_guessers) == len(non_narrator_agents):
                for idx in non_narrator_agents:
                    scorers[idx] += 2
            else:
                scorers[narrator_idx] += 3
                for idx in correct_guessers:
                    scorers[idx] += 3
            return scorers, received_votes

        if len(correct_guessers) == 0 or len(correct_guessers) == len(non_narrator_agents):
            for idx in non_narrator_agents:
                scorers[idx] += 2
        else:
            scorers[narrator_idx] += 3
            for idx in correct_guessers:
                scorers[idx] += 3

        for agent_idx in non_narrator_agents:
            option_idx = self._option_index_of_agent(played_cards, agent_idx)
            scorers[agent_idx] += min(3, received_votes[option_idx])

        return scorers, received_votes

    def test_narrador_acertou_parcial(self):
        """Caso normal: alguns acertaram, outros não."""
        played_cards = [
            {"option": 0, "agent": 0, "card_id": 14},
            {"option": 1, "agent": 1, "card_id": 87},
            {"option": 2, "agent": 2, "card_id": 33},
            {"option": 3, "agent": 3, "card_id": 52},
            {"option": 4, "agent": 4, "card_id": 19},
            {"option": 5, "agent": 5, "card_id": 61},
        ]
        votes = [[], [0, 3], [0, 4], [2, 4], [0, 2], [1, 2]]
        scores, received = self._apply_scoring(0, played_cards, votes)
        self.assertEqual(received, [3, 1, 3, 1, 2, 0])
        self.assertEqual(scores, [3, 4, 6, 1, 5, 0])

    def test_ninguem_acertou(self):
        """Se ninguém votou na carta do narrador."""
        played_cards = [{"option": i, "agent": i, "card_id": i} for i in range(6)]
        votes = [[], [1, 2], [1, 2], [1, 2], [1, 2], [1, 2]]
        scores, _ = self._apply_scoring(0, played_cards, votes)
        self.assertEqual(scores[0], 0)
        for i in range(1, 6):
            self.assertGreaterEqual(scores[i], 2)

    def test_todos_acertaram(self):
        """Se todos votaram na carta do narrador."""
        played_cards = [{"option": i, "agent": i, "card_id": i} for i in range(6)]
        votes = [[], [0, 1], [0, 2], [0, 3], [0, 4], [0, 5]]
        scores, _ = self._apply_scoring(0, played_cards, votes)
        self.assertEqual(scores[0], 0)
        for i in range(1, 6):
            self.assertGreaterEqual(scores[i], 2)

    def test_maximo_6_pts_por_rodada(self):
        """Nenhum agente pode ganhar mais que 6 pontos em uma rodada."""
        played_cards = [{"option": i, "agent": i, "card_id": i} for i in range(6)]
        votes = [[], [0, 2], [0, 3], [0, 4], [0, 1], [0, 2]]
        scores, _ = self._apply_scoring(0, played_cards, votes)
        for s in scores:
            self.assertLessEqual(s, 6)

    def test_simplified_scoring(self):
        """Versão simplificada para testes rápidos."""
        played_cards = [{"option": i, "agent": i, "card_id": i} for i in range(6)]
        votes = [[], [0, 2], [0, 3], [0, 4], [1, 2], [1, 2]]
        scores, _ = self._apply_scoring(0, played_cards, votes, simplified=True)
        self.assertEqual(scores[0], 3)
        self.assertEqual(scores[1], 3)
        self.assertEqual(scores[2], 3)
        self.assertEqual(scores[3], 3)
        self.assertEqual(scores[4], 0)
        self.assertEqual(scores[5], 0)


class TestStrategyHelpers(unittest.TestCase):
    """Testa funções auxiliares de estratégia do BaseAgent/LLMAgent."""

    @classmethod
    def setUpClass(cls):
        try:
            from base_agent import BaseAgent
            cls.agent = BaseAgent("TestAgent", llm_url="http://localhost:9000")
            cls.can_test = True
        except ImportError:
            cls.can_test = False

    def test_normalize_words(self):
        if not self.can_test:
            self.skipTest("base_agent not available")
        result = self.agent._normalize_text_for_match("Olá, Mundo!!!")
        self.assertEqual(result, "olá mundo")

    def test_extract_keywords(self):
        if not self.can_test:
            self.skipTest("base_agent not available")
        result = self.agent._extract_keywords("Isso é um teste simples para validar")
        self.assertIn("teste", result)
        self.assertIn("simples", result)
        self.assertIn("validar", result)

    def test_song_keywords(self):
        if not self.can_test:
            self.skipTest("base_agent not available")
        song = {"title": "Garota de Ipanema", "lyrics": "Olha que coisa mais linda mais cheia de graça"}
        kws = self.agent._song_keywords(song, limit=3)
        self.assertTrue(len(kws) <= 3)
        self.assertTrue(all(len(w) > 2 for w in kws))

    def test_sanitize_clue_removes_prefix(self):
        if not self.can_test:
            self.skipTest("base_agent not available")
        result = self.agent._sanitize_clue("Dica: amor e saudade", max_words=6, lyrics="letra qualquer")
        self.assertNotIn("Dica:", result)

    def test_sanitize_clue_respects_max_words(self):
        if not self.can_test:
            self.skipTest("base_agent not available")
        result = self.agent._sanitize_clue("uma dica muito longa para testar o limite", max_words=3, lyrics="letra qualquer")
        words = result.split()
        self.assertLessEqual(len(words), 3)

    def test_sanitize_clue_fallback_on_empty(self):
        if not self.can_test:
            self.skipTest("base_agent not available")
        result = self.agent._sanitize_clue("", max_words=6, lyrics="letra de musica brasileira para teste")
        self.assertTrue(len(result) > 0)

    def test_extract_json_object(self):
        if not self.can_test:
            self.skipTest("base_agent not available")
        result = self.agent._extract_json_object('{"ranking": [1, 2, 3]}')
        self.assertIsNotNone(result)
        self.assertEqual(result["ranking"], [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
