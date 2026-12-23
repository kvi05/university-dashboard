package com.example.animsample

import kotlin.random.Random

enum class GameStatus { PLAYING, WON, LOST }

data class WordGame(val word: String, val entered: String = "", val mistake: Char? = null) {
    val status: GameStatus
        get() = when {
            mistake != null -> GameStatus.LOST
            entered == word -> GameStatus.WON
            else -> GameStatus.PLAYING
        }

    fun select(letter: Char): WordGame = when {
        status != GameStatus.PLAYING -> this
        letter == word[entered.length] -> copy(entered = entered + letter)
        else -> copy(mistake = letter)
    }

    // Empty cells make letters appear and disappear. Every field has the next required letter.
    fun field(alphabet: String, random: Random = Random.Default): List<Char?> {
        if (status != GameStatus.PLAYING) return List(12) { null }
        val letters = MutableList<Char?>(12) { null }
        val cells = letters.indices.shuffled(random).take(random.nextInt(6, 10))
        cells.forEach { letters[it] = alphabet.random(random) }
        letters[cells.first()] = word[entered.length]
        return letters
    }
}
