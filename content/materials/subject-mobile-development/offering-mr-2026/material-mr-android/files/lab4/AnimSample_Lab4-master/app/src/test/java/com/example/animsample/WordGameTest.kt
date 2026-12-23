package com.example.animsample

import org.junit.Assert.*
import org.junit.Test
import kotlin.random.Random

class WordGameTest {
    @Test fun repeatedLettersAndVictory() {
        var game = WordGame("БАНАН")
        "БАНАН".forEach { game = game.select(it) }
        assertEquals("БАНАН", game.entered)
        assertEquals(GameStatus.WON, game.status)
        assertEquals(game, game.select('Я'))
    }

    @Test fun wrongLetterEndsRoundImmediately() {
        val game = WordGame("КОШКА").select('К').select('А')
        assertEquals("К", game.entered)
        assertEquals('А', game.mistake)
        assertEquals(GameStatus.LOST, game.status)
        assertEquals(game, game.select('О'))
    }

    @Test fun randomFieldsAlwaysContainNextLetterAndEmptyCells() {
        val random = Random(42)
        val game = WordGame("КОШКА").select('К')
        val fields = (1..100).map { game.field("АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ", random) }
        fields.forEach {
            assertEquals(12, it.size)
            assertTrue(it.contains('О'))
            assertTrue(it.any { cell -> cell == null })
        }
        assertTrue(fields.distinct().size > 1)
    }
}
