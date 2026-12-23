package com.example.graphicbuilder

import kotlin.math.abs
import java.util.Locale

data class GraphRange(val min: Double, val max: Double) {
    val yMin get() = cubic(min)
    val yMax get() = cubic(max)

    companion object {
        fun parse(min: String, max: String): GraphRange? {
            val a = min.trim().replace(',', '.').toDoubleOrNull() ?: return null
            val b = max.trim().replace(',', '.').toDoubleOrNull() ?: return null
            if (!a.isFinite() || !b.isFinite() || a >= b) return null
            val range = GraphRange(a, b)
            val dx = b - a
            val dy = range.yMax - range.yMin
            return range.takeIf {
                dx.isFinite() && dy.isFinite() && dy > 0.0 &&
                    dx > maxOf(abs(a), abs(b)) * 1e-12
            }
        }
    }
}

fun cubic(x: Double): Double = x * x * x / 2.0

fun formatNumber(value: Double): String = when {
    value == 0.0 -> "0"
    abs(value) >= 1e5 || abs(value) < 0.001 -> String.format(Locale.getDefault(), "%.2e", value)
    else -> String.format(Locale.getDefault(), "%.3f", value).trimEnd('0').trimEnd('.', ',')
}
