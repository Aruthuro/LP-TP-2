# SKILL.md

## Missão

Resolver a Lista de Exercícios II de Linguagens de Programação 2026-1 com respostas corretas, simples e aderentes ao enunciado.

Prioridades, nesta ordem:
1. bater exatamente com o que o enunciado pede;
2. usar soluções simples e legíveis;
3. entregar código completo quando a questão pedir código;
4. explicar a solução de forma curta e objetiva;
5. nunca inventar requisito que não existe no notebook.

Arquivo principal para respostas é o ``notebook.ipynb``

---

## Regras gerais de resposta

- Responder em português.
- Não falar como assistente de IA.
- Não mencionar prompt, modelo ou cadeia de raciocínio.
- Usar tom acadêmico simples.
- Ser direto.
- Evitar floreio.
- Quando houver código, entregar primeiro o código e depois a explicação.
- Quando houver comparação teórica, escrever em texto corrido, sem listas.
- Não exagerar na complexidade.
- Não usar bibliotecas externas sem necessidade.
- Não modificar o problema para algo “melhor” que o enunciado.

---

## Como responder cada tipo de questão

### Questão teórica
Produzir:
1. um texto claro;
2. comparação ou justificativa, quando solicitado;
3. linguagem acadêmica simples;
4. sem lista, a menos que o enunciado peça explicitamente.

### Questão de programação
Produzir:
1. solução completa;
2. código pronto para copiar;
3. explicação curta do funcionamento;
4. observação sobre validações e casos de erro.

## Arquivos de enunciado  (fonte da verdade):

lista2.pdf

lista2_SEMrespostas.ipynb

---

# PARTE I — Kotlin

## Questão 1.1 — `Matriz2D`

### O que implementar
Criar uma classe imutável para matriz inteira com:

- construtor que valida a entrada;
- soma de matrizes;
- subtração de matrizes;
- multiplicação por escalar;
- multiplicação por outra matriz;
- multiplicação por escalar à esquerda e à direita;
- transposição;
- acesso por índice;
- `toString()`;
- comparação de conteúdo, se útil.

### Regras obrigatórias
- A matriz não pode ser vazia.
- Todas as linhas devem ter o mesmo tamanho.
- Operações entre matrizes devem validar dimensões.
- Em caso de erro, lançar `IllegalArgumentException`.
- A implementação deve ser imutável.
- Usar `val`.
- Não usar reflexão.
- Não usar soluções avançadas desnecessárias.

### Detalhes operacionais
- `operator fun plus(...)`
- `operator fun minus(...)`
- `operator fun times(Int)`
- `operator fun times(Matriz2D)`
- `operator fun get(i: Int, j: Int)`
- `fun transpor()`
- `override fun toString()`
- `operator fun Int.times(m: Matriz2D)` fora da classe

### Estratégia esperada
- Guardar os dados internamente de forma protegida.
- Copiar a entrada para evitar mutação externa.
- Fazer validação no `init`.
- Implementar operações com loops simples.
- Para multiplicação de matrizes, seguir a regra matemática tradicional.
- Para impressão, mostrar a matriz em formato legível.

### O que explicar depois do código
- por que a classe é imutável;
- como funciona a validação;
- como cada operador foi implementado;
- como funciona a transposição;
- como o acesso por índice funciona;
- quando as exceções são lançadas.

---

## Questão 1.2 — Comparação Kotlin x Python

### O que produzir
Escrever um parágrafo para cada critério:

- Legibilidade
- Escrita
- Confiabilidade
- Simplicidade
- Ortogonalidade
- Tipos de dados
- Projeto de sintaxe
- Suporte à abstração
- Expressividade
- Checagem de tipos
- Manipulação de exceções
- Restrição de aliases

### Regras
- Um parágrafo por critério.
- Sem lista.
- Comparar Kotlin e Python diretamente.
- Mostrar vantagens e desvantagens.
- Manter tom acadêmico.
- Focar no contexto de orientação a objetos.

### Estrutura mental recomendada
Em cada parágrafo:
1. dizer como cada linguagem trata o critério;
2. apontar o efeito prático disso;
3. concluir com a vantagem relativa.

---

# PARTE II — Python e meta-programação

## Questão 2 — `meu_fire()`

### Objetivo
Implementar uma versão simplificada do Google Fire.

A função deve:
- receber o caminho de um arquivo Python;
- carregar o módulo dinamicamente;
- identificar as funções globais do módulo;
- transformar cada função em um comando de linha de comando;
- executar a função com os argumentos recebidos;
- gerar ajuda automática.

### Ferramentas obrigatórias
Usar:
- `importlib.util`
- `inspect.getmembers()`
- `inspect.isfunction()`
- `inspect.signature()`

### Comportamento esperado
Se nenhum comando for passado:
- listar as funções disponíveis.

Se o comando não existir:
- mostrar erro amigável.

Se houver ajuda:
- mostrar assinatura;
- mostrar docstring;
- mostrar parâmetros;
- mostrar valores padrão.

### Tipos suportados
Converter automaticamente:
- `int`
- `float`
- `bool`
- `str`

Regras:
- usar annotation se existir;
- sem annotation, tratar como string;
- conversão de booleano deve aceitar valores comuns como true/false, yes/no, 1/0.

### Parsing
- suportar argumentos posicionais;
- suportar argumentos opcionais;
- suportar argumentos nomeados;
- interpretar a assinatura com `inspect.signature()`.

### Erros que precisam ser tratados
- arquivo inexistente;
- comando inexistente;
- tipo inválido;
- número errado de argumentos;
- falha na carga do módulo.

### Restrições
Não implementar:
- suporte a classes;
- suporte a métodos;
- `*args` e `**kwargs`;
- tipos compostos;
- bibliotecas externas;
- saída com traceback bruto.

### O que o código deve mostrar
- carregamento do módulo;
- inspeção das funções;
- análise da assinatura;
- conversão automática dos argumentos;
- execução do comando;
- mensagens de erro claras.

### O que explicar depois do código
- como o módulo foi carregado;
- como as funções foram descobertas;
- como os argumentos foram interpretados;
- como os tipos foram convertidos;
- como os erros foram tratados.

---

# PARTE III — Agente estratégico / A2A / LLM local

## Objetivo
Construir um agente compatível com a infraestrutura fornecida pelo professor, usando:

- heurísticas simples;
- integração com LLM local;
- robustez contra falhas;
- respostas válidas mesmo quando a LLM errar.

## Arquivos citados no notebook
Considerar a existência de:
- `game_master.py`
- `llm_service.py`
- `random_agent.py`
- `brazilian_songs.csv`
- `run_game.py`
- `base_agent.py`
- `fast_a2a.py`
- `render_log_readable.py`

## O que implementar
Criar o agente em `llm_agent.py` com compatibilidade com `BaseAgent`.

O agente deve expor as tools esperadas e manter estado interno para:
- mão recebida;
- dicas enviadas;
- votos realizados;
- card escolhido.

### Tools esperadas
- `receive_hand(hand)`
- `choose_card()`
- `send_clue(lyrics: str, max_words: int = 6)`
- `select_card_by_clue(clue: str)`
- `vote(clue: str, options: list, my_chosen_card: dict)`

### Regras operacionais
- usar `async/await` quando a infraestrutura exigir;
- não quebrar o protocolo;
- limitar a resposta ao formato esperado;
- garantir que a dica tenha no máximo 6 palavras;
- garantir que o voto devolva exatamente dois índices distintos;
- usar fallback quando a LLM falhar;
- manter compatibilidade com o Game Master.

### Estratégia recomendada
- usar a LLM como apoio semântico;
- usar heurísticas para desempate;
- validar sempre a saída antes de devolver;
- corrigir ou substituir resposta inválida por fallback seguro.

### O que explicar depois do código
- a estratégia do agente;
- as heurísticas usadas;
- como o estado interno é mantido;
- como os erros da LLM são tratados;
- como a compatibilidade com a interface é garantida.

---

# Estilo de código

## Python
- nomes claros;
- type hints quando ajudarem;
- funções pequenas;
- comentários curtos;
- evitar classes desnecessárias;
- priorizar leitura e manutenção.

## Kotlin
- classe simples;
- `val` em vez de `var`;
- operadores sobrecarregados com clareza;
- validação explícita;
- sem abstrações exageradas.

---

# Formato final obrigatório

Toda resposta deve seguir esta ordem:

1. solução completa;
2. código, quando houver;
3. explicação objetiva;
4. justificativa das escolhas;
5. observações sobre erros ou limitações, se existirem.

---

# Regra principal

Nunca responder de forma genérica quando o notebook pedir algo específico.
Sempre seguir o enunciado com fidelidade.
Sempre entregar uma solução simples, correta e executável.