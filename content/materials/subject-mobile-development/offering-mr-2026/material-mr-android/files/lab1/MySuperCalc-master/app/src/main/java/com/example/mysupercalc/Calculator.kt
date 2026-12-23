package com.example.mysupercalc

enum class Operation { ADD, SUBTRACT, MULTIPLY, DIVIDE }

enum class CalculationError { INVALID_FIRST, INVALID_SECOND, DIVISION_BY_ZERO, NON_FINITE_RESULT }

data class Calculation(val value: Double? = null, val error: CalculationError? = null)

private val decimalPattern = Regex("[+-]?(?:[0-9]+(?:\\.[0-9]*)?|\\.[0-9]+)(?:[eE][+-]?[0-9]+)?")

private fun parseOperand(text: String): Double? {
    val normalized = text.trim().replace(',', '.')
    if (!decimalPattern.matches(normalized)) return null
    return normalized.toDoubleOrNull()?.takeIf { it.isFinite() }
}

fun calculateOperands(first: String, second: String, operation: Operation): Calculation {
    val a = parseOperand(first) ?: return Calculation(error = CalculationError.INVALID_FIRST)
    val b = parseOperand(second) ?: return Calculation(error = CalculationError.INVALID_SECOND)
    if (operation == Operation.DIVIDE && b == 0.0) {
        return Calculation(error = CalculationError.DIVISION_BY_ZERO)
    }
    val result = when (operation) {
        Operation.ADD -> a + b
        Operation.SUBTRACT -> a - b
        Operation.MULTIPLY -> a * b
        Operation.DIVIDE -> a / b
    }
    return if (result.isFinite()) Calculation(value = result)
    else Calculation(error = CalculationError.NON_FINITE_RESULT)
}
