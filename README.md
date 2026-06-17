# LP-TP-2 — Linguagens de Programação 2026-1 (UFAM)

**Professor:** Dr. Marco Cristo

Lista de Exercícios II: Programação OO, Meta-programação, Agentes e LLMs.

---

## Estrutura do Projeto

```
.
├── Matriz2D.kt              # Parte I - Implementação Kotlin
├── Matriz2DTest.kt          # Parte I - Testes Kotlin
├── meu_fire.py              # Parte II - CLI com metaprogramação
├── exemplo.py               # Módulo de exemplo para meu_fire.py
├── test_meu_fire.py         # Testes da Parte II
├── test_nota_secreta.py     # Testes da Parte III
├── lista2_SEMrespostas.ipynb # Notebook com respostas preenchidas
├── notebook.ipynb           # Notebook completo (gabarito)
├── nota-secreta-a2a-alunos/ # Parte III - Jogo Nota Secreta
│   ├── llm_agent.py         # Agente estratégico (ENTREGA)
│   ├── base_agent.py        # Classe base do agente
│   ├── random_agent.py      # Agente aleatório (baseline)
│   ├── game_master.py       # Coordenador da partida
│   ├── llm_service.py       # Serviço LLM centralizado
│   ├── fasta2a.py           # Camada A2A (JSON-RPC)
│   ├── run_game.py          # Orquestrador da execução
│   ├── brazilian_songs.csv  # Base de músicas
│   ├── render_log_readable.py # Leitor de logs
│   └── tests/
│       └── test_scoring.py  # Testes de pontuação
└── README.md
```

---

## Parte I — Matriz2D em Kotlin

Classe imutável que representa uma matriz m×n de inteiros com operadores sobrecarregados.

### Compilar e Executar

```bash
# Compilar
kotlinc Matriz2D.kt -include-runtime -d Matriz2D.jar

# Executar (mostra resultados dos testes no main)
java -jar Matriz2D.jar
```

### Operações

| Operação | Sintaxe | Comportamento |
|----------|---------|---------------|
| Soma | `a + b` | Elemento a elemento |
| Subtração | `a - b` | Elemento a elemento |
| Mult. escalar (dir.) | `a * 2` | Todos × 2 |
| Mult. escalar (esq.) | `2 * a` | Todos × 2 |
| Mult. matricial | `a * b` | Produto matricial |
| Transposição | `a.transpor()` | Linhas ↔ Colunas |
| Acesso | `a[i, j]` | Elemento (i, j) |
| String | `println(a)` | `[[1, 2], [3, 4]]` |
| Igualdade | `a == b` | Compara conteúdo |

### Testes

```bash
kotlinc Matriz2D.kt Matriz2DTest.kt -include-runtime -d Matriz2DTest.jar
java -jar Matriz2DTest.jar
```

---

## Parte II — meu_fire.py (mini-Fire)

Implementação simplificada da biblioteca [Fire](https://github.com/google/python-fire) usando metaprogramação. Converte funções Python em comandos CLI automaticamente.

### Uso

```bash
python3 meu_fire.py <arquivo.py> [comando] [args...]
```

### Exemplos

```bash
# Ajuda geral
python3 meu_fire.py exemplo.py --help

# Executar função com argumentos
python3 meu_fire.py exemplo.py ola --nome Ana

# Argumento posicional + nomeado
python3 meu_fire.py exemplo.py soma 10 --b 20

# Flag booleana
python3 meu_fire.py exemplo.py ativo --debug

# Ajuda de um comando específico
python3 meu_fire.py exemplo.py soma --help
```

### Funcionalidades

- Carregamento dinâmico de módulo via `importlib.util`
- Identificação de funções globais (ignora imports e funções internas)
- Parsing de `int`, `float`, `str`, `bool` (flags)
- Docstring no formato mínimo e Google style
- Tratamento de erros: arquivo não encontrado, comando inexistente, tipo inválido

### Testes

```bash
python3 -m unittest test_meu_fire -v
```

---

## Parte III — Nota Secreta

Jogo multiagente baseado em Dixit com músicas brasileiras. LLM no núcleo semântico das decisões.

### Arquitetura

```
┌─────────────────────────────┐
│ Game Master (porta ~8000)   │
│ Gerencia o fluxo do jogo    │
└────────┬────────────────────┘
         │ A2A / JSON-RPC
┌────────▼────────────────────┐
│ 6 Agentes (portas ~8001+)   │
│ Tools: receive_hand,        │
│ choose_card, send_clue,     │
│ select_card_by_clue, vote   │
└────────┬────────────────────┘
         │ HTTP / REST
┌────────▼────────────────────┐
│ LLM Service (porta ~9000)   │
│ Phi-3.5-mini-instruct GGUF  │
└─────────────────────────────┘
```

### Setup

```bash
cd nota-secreta-a2a-alunos
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Execução Rápida (Modo Mock — sem modelo LLM)

```bash
python3 run_game.py --force-mock
```

### Execução com Modelo Real

Baixe o modelo GGUF:

```bash
wget https://huggingface.co/bartowski/Phi-3.5-mini-instruct-GGUF/resolve/main/Phi-3.5-mini-instruct-Q4_K_M.gguf
```

Execute:

```bash
python3 run_game.py --model Phi-3.5-mini-instruct-Q4_K_M.gguf
```

### Opções

| Flag | Descrição |
|------|-----------|
| `--force-mock` | Simula LLM (não requer modelo) |
| `--all-strategic` | 6 agentes estratégicos (vs 1 + 5 aleatórios) |
| `--model <path>` | Caminho para modelo GGUF |
| `--db <path>` | Base CSV alternativa de músicas |
| `--llm-max-concurrency N` | Concorrência do serviço LLM |

### Execução Manual Passo a Passo

```bash
# Terminal 1: LLM Service
python3 llm_service.py --model modelo.gguf --port 9000 --max-concurrency 1

# Terminal 2: Game Master
python3 game_master.py --port 8000 --db brazilian_songs.csv --target-score 30 --log-dir logs

# Terminais 3-8: Agentes
python3 llm_agent.py http://127.0.0.1:8000 --port 8001 --name LLMAgent_1
python3 random_agent.py http://127.0.0.1:8000 --port 8002 --name RandomAgent_2
python3 random_agent.py http://127.0.0.1:8000 --port 8003 --name RandomAgent_3
python3 random_agent.py http://127.0.0.1:8000 --port 8004 --name RandomAgent_4
python3 random_agent.py http://127.0.0.1:8000 --port 8005 --name RandomAgent_5
python3 random_agent.py http://127.0.0.1:8000 --port 8006 --name RandomAgent_6
```

Depois registre e inicie:

```bash
for i in $(seq 1 6); do
  curl -X POST http://127.0.0.1:8000/register \
    -H "Content-Type: application/json" \
    -d "{\"name\":\"Agent_$i\",\"url\":\"http://127.0.0.1:800$i\",\"kind\":\"strategic\"}"
done
curl -X POST http://127.0.0.1:8000/play
```

### Estratégia do Agente (llm_agent.py)

- **choose_card**: LLM (temp=0.3) avalia qual carta permite dica criativa; fallback por `_optimality_score`
- **send_clue**: LLM (temp=0.8) gera dica curta capturando o tema/sentimento; sanitização e fallback
- **select_card_by_clue**: LLM (temp=0.2) escolhe a carta que melhor combina; fallback por similaridade de keywords
- **vote**: LLM (temp=0.2) identifica as 2 opções mais prováveis do narrador; fallback por pontuação

### Logs

```bash
# Logs salvos em nota-secreta-a2a-alunos/logs/
python3 render_log_readable.py logs/partida_*.json
```

### Testes

```bash
# Testes de pontuação
python3 -m unittest tests.test_scoring -v

# Testes completos
python3 -m unittest test_nota_secreta test_meu_fire -v
```

---

## Requisitos de Hardware

- **RAM**: 8 GB (mínimo) / 16 GB (recomendado)
- **CPU**: 4+ cores
- **GPU**: Não obrigatória (modelo quantizado em CPU)
- **Disco**: ~5 GB para o modelo LLM
