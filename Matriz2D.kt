class Matriz2D(dados: List<List<Int>>) {
    private val dados: List<List<Int>> = dados.map { it.toList() }

    val linhas: Int = this.dados.size
    val colunas: Int = this.dados.first().size

    init {
        require(this.dados.isNotEmpty()) { "Matriz não pode ser vazia" }
        val primeiraLinha = this.dados.first().size
        require(this.dados.all { it.size == primeiraLinha }) {
            "Todas as linhas devem ter o mesmo tamanho"
        }
    }

    operator fun plus(outra: Matriz2D): Matriz2D {
        require(this.linhas == outra.linhas && this.colunas == outra.colunas) {
            "Dimensões diferentes para soma: ${this.linhas}x${this.colunas} != ${outra.linhas}x${outra.colunas}"
        }
        val novoDados = this.dados.mapIndexed { i, linha ->
            linha.mapIndexed { j, valor -> valor + outra.dados[i][j] }
        }
        return Matriz2D(novoDados)
    }

    operator fun minus(outra: Matriz2D): Matriz2D {
        require(this.linhas == outra.linhas && this.colunas == outra.colunas) {
            "Dimensões diferentes para subtração"
        }
        val novoDados = this.dados.mapIndexed { i, linha ->
            linha.mapIndexed { j, valor -> valor - outra.dados[i][j] }
        }
        return Matriz2D(novoDados)
    }

    operator fun times(escalar: Int): Matriz2D {
        val novoDados = this.dados.map { linha ->
            linha.map { valor -> valor * escalar }
        }
        return Matriz2D(novoDados)
    }

    operator fun times(outra: Matriz2D): Matriz2D {
        require(this.colunas == outra.linhas) {
            "Dimensões incompatíveis para multiplicação: ${this.linhas}x${this.colunas} * ${outra.linhas}x${outra.colunas}"
        }
        val novoDados = List(this.linhas) { i ->
            List(outra.colunas) { j ->
                var soma = 0
                for (k in 0 until this.colunas) {
                    soma += this.dados[i][k] * outra.dados[k][j]
                }
                soma
            }
        }
        return Matriz2D(novoDados)
    }

    fun transpor(): Matriz2D {
        val novoDados = List(this.colunas) { j ->
            List(this.linhas) { i -> this.dados[i][j] }
        }
        return Matriz2D(novoDados)
    }

    operator fun get(i: Int, j: Int): Int {
        return this.dados[i][j]
    }

    override fun toString(): String {
        return this.dados.joinToString(separator = ", ", prefix = "[", postfix = "]") { linha ->
            linha.joinToString(separator = ", ", prefix = "[", postfix = "]")
        }
    }

    override fun equals(other: Any?): Boolean {
        if (this === other) return true
        if (other !is Matriz2D) return false
        return this.dados == other.dados
    }

    override fun hashCode(): Int {
        return this.dados.hashCode()
    }
}

operator fun Int.times(matriz: Matriz2D): Matriz2D {
    return matriz * this
}

fun main() {
    val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
    val b = Matriz2D(listOf(listOf(0, 1), listOf(1, 0)))

    println("a + b = ${a + b}")       // [[1, 3], [4, 4]]
    println("a - b = ${a - b}")       // [[1, 1], [2, 4]]
    println("a * b = ${a * b}")       // [[2, 1], [4, 3]]
    println("2 * a = ${2 * a}")       // [[2, 4], [6, 8]]
    println("a * 3 = ${a * 3}")       // [[3, 6], [9, 12]]
    println("a.transpor() = ${a.transpor()}") // [[1, 3], [2, 4]]
    println("a[0, 1] = ${a[0, 1]}")     // 2
    println("a == b = ${a == b}")       // false
    println("a == Matriz2D(listOf(listOf(1, 2), listOf(3, 4))) = ${a == Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))}") // true

    // Testes de exceção
    try {
        Matriz2D(listOf(listOf(1, 2), listOf(3)))
    } catch (e: IllegalArgumentException) {
        println("Erro esperado: ${e.message}")
    }

    try {
        a * Matriz2D(listOf(listOf(1, 2, 3)))
    } catch (e: IllegalArgumentException) {
        println("Erro esperado: ${e.message}")
    }
}
