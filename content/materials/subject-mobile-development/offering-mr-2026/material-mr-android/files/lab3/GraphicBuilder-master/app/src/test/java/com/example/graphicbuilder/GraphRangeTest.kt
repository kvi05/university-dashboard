package com.example.graphicbuilder

import org.junit.Assert.*
import org.junit.Test

class GraphRangeTest {
    @Test fun functionAndBounds() {
        val range = GraphRange.parse("-3", "6")!!
        assertEquals(-13.5, range.yMin, 0.0)
        assertEquals(108.0, range.yMax, 0.0)
        assertEquals(0.0, cubic(0.0), 0.0)
        assertTrue(GraphRange.parse("1", "3")!!.yMin > 0)
        assertTrue(GraphRange.parse("-3", "-1")!!.yMax < 0)
        assertEquals(1.5, GraphRange.parse(" 1,5 ", "2e1")!!.min, 0.0)
    }
    @Test fun rejectsInvalidRanges() {
        for ((a, b) in listOf("" to "3", "x" to "3", "3" to "3", "4" to "3",
            "NaN" to "3", "-Infinity" to "3", "1e200" to "2e200",
            "1e-200" to "2e-200", "1" to "1.00000000000001")) {
            assertNull("$a .. $b", GraphRange.parse(a, b))
        }
    }
}
