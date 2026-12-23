package com.example.mysupercalc

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class CalculatorTest {
    @Test
    fun calculatesAllOperationsWithFractionalAndNegativeValues() {
        val expected = mapOf(Operation.ADD to -1.5, Operation.SUBTRACT to -5.5,
            Operation.MULTIPLY to -7.0, Operation.DIVIDE to -1.75)
        expected.forEach { (operation, value) ->
            val result = calculateOperands("-3.5", "2", operation)
            assertNull(result.error)
            assertEquals(value, result.value!!, 0.000001)
        }
    }

    @Test
    fun acceptsCommaAndSurroundingSpaces() {
        assertEquals(4.0, calculateOperands(" 1,5 ", "2.5", Operation.ADD).value!!, 0.000001)
    }

    @Test
    fun rejectsInvalidAndNonFiniteInputs() {
        listOf("", " ", "abc", "1,2.3", "NaN", "Infinity", "1e309").forEach { input ->
            assertEquals(CalculationError.INVALID_FIRST, calculateOperands(input, "2", Operation.ADD).error)
            assertEquals(CalculationError.INVALID_SECOND, calculateOperands("2", input, Operation.ADD).error)
        }
    }

    @Test
    fun rejectsBothSignsOfZeroDivisor() {
        listOf("0", "-0.0", "0,0").forEach { zero ->
            assertEquals(CalculationError.DIVISION_BY_ZERO, calculateOperands("2", zero, Operation.DIVIDE).error)
        }
    }

    @Test
    fun rejectsOverflow() {
        assertEquals(CalculationError.NON_FINITE_RESULT,
            calculateOperands("1e308", "1e308", Operation.MULTIPLY).error)
    }
}
