/* Testes para Matriz2D - Parte I */

fun main() {
    var passou = 0
    var falhou = 0

    fun assertEquals(expected: Any?, actual: Any?, msg: String) {
        if (expected != actual) {
            println("FALHOU: $msg — esperava $expected, obteve $actual")
            falhou++
        } else {
            println("PASSOU: $msg")
            passou++
        }
    }

    fun assertFails(msg: String, block: () -> Unit) {
        try {
            block()
            println("FALHOU: $msg — deveria lançar exceção")
            falhou++
        } catch (e: IllegalArgumentException) {
            println("PASSOU: $msg")
            passou++
        }
    }

    // 1. Criacao de matriz valida
    val m = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
    assertEquals(2, m.linhas, "linhas = 2")
    assertEquals(2, m.colunas, "colunas = 2")

    // 2. Soma
    val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
    val b = Matriz2D(listOf(listOf(0, 1), listOf(1, 0)))
    assertEquals(Matriz2D(listOf(listOf(1, 3), listOf(4, 4))), a + b, "soma")

    // 3. Subtracao
    assertEquals(Matriz2D(listOf(listOf(1, 1), listOf(2, 4))), a - b, "subtracao")

    // 4. Multiplicacao por constante direita
    assertEquals(Matriz2D(listOf(listOf(3, 6), listOf(9, 12))), a * 3, "mult escalar direita")

    // 5. Multiplicacao por constante esquerda
    assertEquals(Matriz2D(listOf(listOf(2, 4), listOf(6, 8))), 2 * a, "mult escalar esquerda")

    // 6. Multiplicacao matricial
    assertEquals(Matriz2D(listOf(listOf(2, 1), listOf(4, 3))), a * b, "mult matricial")

    // 7. Transposicao
    assertEquals(Matriz2D(listOf(listOf(1, 3), listOf(2, 4))), a.transpor(), "transposicao")

    // 8. Acesso a elemento
    assertEquals(2, a[0, 1], "acesso a[0,1]")
    assertEquals(3, a[1, 0], "acesso a[1,0]")

    // 9. toString
    assertEquals("[[1, 2], [3, 4]]", a.toString(), "toString")

    // 10. equals
    assertEquals(true, a == Matriz2D(listOf(listOf(1, 2), listOf(3, 4))), "equals")
    assertEquals(false, a == b, "diferentes")

    // 11. Excecao: linhas de tamanhos diferentes
    assertFails("linhas de tamanhos diferentes") {
        Matriz2D(listOf(listOf(1, 2), listOf(3)))
    }

    // 12. Excecao: dimensoes incompatíveis para multiplicacao
    assertFails("mult com dimensoes incompativeis") {
        a * Matriz2D(listOf(listOf(1, 2, 3)))
    }

    // 13. Excecao: soma com dimensoes diferentes
    assertFails("soma com dimensoes diferentes") {
        a + Matriz2D(listOf(listOf(1, 2, 3), listOf(4, 5, 6)))
    }

    println("\n---")
    println("Resultado: $passou passaram, $falhou falharam")
    if (falhou > 0) println("ALGUNS TESTES FALHARAM!")
    else println("TODOS OS TESTES PASSARAM!")
}
