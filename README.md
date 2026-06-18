# LP-TP-2 — Linguagens de Programação 2026-1 (UFAM)

## Integrantes

- Luiz Henrique Barbosa Costa (22351234)
- Arthur Vinício Capucho Silva (22351675)

---

## Instalação

O ambiente padrão é suficiente para Partes I e II (Kotlin + Python 3 padrão).

Para a Parte III (Nota Secreta), instale as dependências:

```bash
cd nota-secreta-a2a-alunos
python -m venv .venv
.venv\Scripts\activate    # Windows
pip install fastapi uvicorn aiohttp pytest llama-cpp-python
```

Modelo LLM opcional (~4 GB):

```bash
# Windows (PowerShell)
Invoke-WebRequest -Uri "https://huggingface.co/bartowski/Phi-3.5-mini-instruct-GGUF/resolve/main/Phi-3.5-mini-instruct-Q4_K_M.gguf" -OutFile "Phi-3.5-mini-instruct-Q4_K_M.gguf"
```

---

## Como Executar

### Parte I — Matriz2D (Kotlin)

```bash
kotlinc Matriz2D.kt -include-runtime -d Matriz2D.jar && java -jar Matriz2D.jar
```

Testes:

```bash
kotlinc Matriz2D.kt Matriz2DTest.kt -include-runtime -d Matriz2DTest.jar && java -jar Matriz2DTest.jar
```

### Parte II — meu_fire.py

```bash
python meu_fire.py exemplo.py --help
python meu_fire.py exemplo.py ola --nome Ana
python meu_fire.py exemplo.py soma 10 --b 20
```

Testes:

```bash
python -m unittest test_meu_fire -v
```

### Parte III — Nota Secreta

**Modo mock (sem LLM, para testes):**

```bash
cd nota-secreta-a2a-alunos
python run_game.py --force-mock
```

**Com modelo real:**

```bash
cd nota-secreta-a2a-alunos
python run_game.py --model Phi-3.5-mini-instruct-Q4_K_M.gguf
```

---

## Exemplo de Saída (2 rodadas completas — modo mock)

```
[run_game] LLM Service em http://127.0.0.1:9000
[run_game] Game Master em http://127.0.0.1:8000
[run_game] Subindo LLMAgent_1 (strategic) em http://127.0.0.1:8001
[run_game] Subindo RandomAgent_2 em http://127.0.0.1:8002
...

[game_master] === Rodada 1 | Narrador: LLMAgent_1 ===
[game_master] Dica: "memória tempo cidade"
[game_master] Cartas jogadas: [Deus Te Proteja de Mim, Conceição, A Namorada, Aquarela, ...]
[game_master] Votos: LLMAgent_1=venceu, RandomAgent_2=[...], ...
[game_master] Placar após rodada 1: [5, 2, 0, 2, 0, 2]

[game_master] === Rodada 2 | Narrador: RandomAgent_2 ===
[game_master] Dica: "saudade em trânsito"
[game_master] Cartas jogadas: [...]
[game_master] Placar após rodada 2: [8, 5, 2, 5, 2, 5]
...

Final scores: [30, 19, 16, 15, 19, 15]
Winner: LLMAgent_1
Total rounds: 7
```

---

## Prompts e Heurísticas do Agente Estratégico

### `choose_card` — Escolha da carta do narrador

**Prompt:** Para cada carta na mão (0-3), o LLM recebe título + trecho da letra e deve responder com um número de 0 a 10 avaliando o **potencial de ambiguidade goldilocks**: uma carta ideal permite criar uma dica que 1-3 jogadores acertem e os outros errem. O prompt instrui explicitamente a evitar os extremos (tão óbvia que todos acertam = 0 pontos; tão abstrata que ninguém acerta = 0 pontos).

**Heurística (`_optimality_score`):** Fallback quando o LLM não retorna um número parseável. Pontua a carta em três eixos:
- **Diversidade vocabular** (0–5): razão de palavras únicas sobre total
- **Comprimento ideal** (0–3): máximo para 30–150 palavras de conteúdo; penaliza letras muito curtas ou muito longas
- **Raridade lexical** (0–2): proporção de palavras que aparecem ≤2 vezes na letra

### `send_clue` — Geração da dica

**Prompt:** Instruções goldilocks — a dica deve capturar a essência da música sem usar palavras do título nem copiar trechos da letra. Deve ser específica o suficiente para alguns jogadores identificarem a carta, mas vaga o suficiente para enganar os demais. Meta à temperatura 0.5 para equilibrar criatividade e coerência.

**Sanitização (`_sanitize_clue`):** Remove prefixos ("dica:", "clue:"), markdown, continuações ("Resposta:"), aspas nas bordas. Rejeita dicas com <2 palavras significativas ou que sejam substring literal da letra. Se tudo falhar, `_fallback_clue_from_lyrics` extrai 2–3 palavras-chave da própria letra.

### `select_card_by_clue` — Adivinhar a carta do narrador

**Prompt:** Formula o problema como teoria da mente — "das 4 cartas na SUA mão, qual delas o narrador ESCOLHEU como a melhor representação para essa dica?". O LLM deve responder apenas com o índice (0–3). Temperatura baixa (0.2) para favorecer consistência.

**Heurística (`_score_song_for_clue`):** Fallback que calcula overlap de palavras-chave entre dica e cada carta, com bônus de 3.0 se alguma palavra da dica está no título da carta, e +1.0 adicional para cada palavra rara (frequência ≤2 na letra) que aparece na dica.

### `vote` — Votação nas cartas adversárias

**Prompt:** Duas etapas no mesmo prompt:
1. "Elimine as cartas que claramente NÃO combinam com a dica"
2. "Das cartas restantes, escolha as DUAS com mais chance de serem a carta do narrador"

Esta abordagem reduz o espaço de 6 opções para 3–4 antes da decisão final. Instrução explícita para não votar na própria carta.

**Fallback:** Ordena todas as opções (exceto a própria) por `_score_song_for_clue` e pega as duas maiores.

---

## Dificuldades Encontradas e Soluções

| Dificuldade | Solução |
|---|---|
| `kotlin.test.Test` não existia no `kotlin-test.jar` do Kotlin 1.5.20 via Chocolatey | Testes reescritos sem dependência externa: `main()` com asserts manuais |
| Modelo Phi-3.5-mini (~4 GB) inviável para testes locais frequentes | Modo mock (`--force-mock`) simula LLM com fallbacks, permitindo validar toda a lógica sem GPU |
| LLM pequena (Phi-3.5) tem dificuldade com análises comparativas de 4–6 cartas no mesmo prompt | Refatorado para ranqueamento individual: cada carta é avaliada separadamente, reduzindo carga cognitiva do modelo |
| LLM frequentemente ignora instruções de formato e retorna textos descritivos em vez de números/índices | Fallbacks heurísticos robustos em todas as funções (`_optimality_score`, `_score_song_for_clue`, `_parse_song_choice`) |
| Dicas muito literais (cópia de trecho da letra) ou muito abstratas | Sanitização rejeita substrings literais; prompt instrói explicitamente evitar extremos (goldilocks zone) |
| Em modo mock, o LLM simulado retorna sempre "memória tempo cidade" | Estrutura de fallbacks garante que o agente jogue corretamente mesmo sem respostas úteis do LLM |
| `\_agent_view_card` omite artista — não é possível usar nome do artista nos prompts | Estratégia adaptada para trabalhar apenas com título + letra (80 palavras) |
