/* Testes para Matriz2D - Parte I */
import kotlin.test.*

class Matriz2DTest {
    @Test
    fun `criacao de matriz valida`() {
        val m = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        assertEquals(2, m.linhas)
        assertEquals(2, m.colunas)
    }

    @Test
    fun `soma de matrizes`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        val b = Matriz2D(listOf(listOf(0, 1), listOf(1, 0)))
        val r = a + b
        assertEquals(Matriz2D(listOf(listOf(1, 3), listOf(4, 4))), r)
    }

    @Test
    fun `subtracao de matrizes`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        val b = Matriz2D(listOf(listOf(0, 1), listOf(1, 0)))
        val r = a - b
        assertEquals(Matriz2D(listOf(listOf(1, 1), listOf(2, 4))), r)
    }

    @Test
    fun `multiplicacao por constante direita`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        val r = a * 3
        assertEquals(Matriz2D(listOf(listOf(3, 6), listOf(9, 12))), r)
    }

    @Test
    fun `multiplicacao por constante esquerda`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        val r = 2 * a
        assertEquals(Matriz2D(listOf(listOf(2, 4), listOf(6, 8))), r)
    }

    @Test
    fun `multiplicacao matricial`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        val b = Matriz2D(listOf(listOf(0, 1), listOf(1, 0)))
        val r = a * b
        assertEquals(Matriz2D(listOf(listOf(2, 1), listOf(4, 3))), r)
    }

    @Test
    fun `transposicao`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        val r = a.transpor()
        assertEquals(Matriz2D(listOf(listOf(1, 3), listOf(2, 4))), r)
    }

    @Test
    fun `acesso a elemento`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        assertEquals(2, a[0, 1])
        assertEquals(3, a[1, 0])
    }

    @Test
    fun `toString`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        assertEquals("[[1, 2], [3, 4]]", a.toString())
    }

    @Test
    fun `equals`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        val b = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        assertEquals(a, b)
    }

    @Test
    fun `matriz com linhas de tamanhos diferentes`() {
        assertFailsWith<IllegalArgumentException> {
            Matriz2D(listOf(listOf(1, 2), listOf(3)))
        }
    }

    @Test
    fun `multiplicacao com dimensoes incompativeis`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        assertFailsWith<IllegalArgumentException> {
            a * Matriz2D(listOf(listOf(1, 2, 3)))
        }
    }

    @Test
    fun `soma com dimensoes diferentes`() {
        val a = Matriz2D(listOf(listOf(1, 2), listOf(3, 4)))
        assertFailsWith<IllegalArgumentException> {
            a + Matriz2D(listOf(listOf(1, 2, 3), listOf(4, 5, 6)))
        }
    }
}
