package com.rahmanyazgan.paralogy

import com.rahmanyazgan.paralogy.data.*
import org.junit.Assert.assertEquals
import org.junit.Test
import java.time.LocalDate

class ParalogyLogicTest {
    @Test
    fun calculatorExpressions() {
        assertEquals(150.0, evaluateExpression("150"), 0.001)
        assertEquals(150.0, evaluateExpression("120+30"), 0.001)
        assertEquals(150.0, evaluateExpression("100+25×2"), 0.001)
        assertEquals(100.0, evaluateExpression("300÷2-50"), 0.001)
    }

    @Test
    fun turkishMoneyFormatting() {
        assertEquals("₺3.982,00", formatMoney(3982.0, "TRY"))
        assertEquals("-₺125,50", formatMoney(-125.5, "TRY"))
        assertEquals("$50,00", formatMoney(50.0, "USD"))
    }

    @Test
    fun monthCustomFirstDayAndRecurring() {
        val (start, end) = periodDateRange(PeriodType.MONTH, LocalDate.of(2026, 12, 14))
        assertEquals("2026-12-01", start)
        assertEquals("2026-12-31", end)

        // Ayın ilk günü 15 ise 14 Aralık bir önceki maaş dönemindedir (15 Kas - 14 Ara)
        val (s15, e15) = periodDateRange(PeriodType.MONTH, LocalDate.of(2026, 12, 14), firstDayMonth = 15)
        assertEquals("2026-11-15", s15)
        assertEquals("2026-12-14", e15)

        assertEquals(LocalDate.of(2027, 1, 14), advanceRecurringDate(LocalDate.of(2026, 12, 14), "monthly"))
    }
}
