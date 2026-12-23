package com.example.animsample

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import org.junit.Rule
import org.junit.Test

class WordGameScreenTest {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()

    private fun target(): String = rule.activity.resources.getStringArray(R.array.words).first {
        rule.onAllNodesWithText(it).fetchSemanticsNodes().isNotEmpty()
    }

    @Test fun collectWordAndStartAnotherRound() {
        val word = target()
        word.forEach { letter ->
            rule.onAllNodesWithText(letter.toString()).filter(hasClickAction()).onFirst().performClick()
        }
        rule.onNodeWithText(rule.activity.getString(R.string.win)).assertIsDisplayed()
        rule.onNodeWithText(rule.activity.getString(R.string.next_game)).performClick()
        rule.onNodeWithText(rule.activity.getString(R.string.progress, 0, target().length)).assertIsDisplayed()
    }

    @Test fun wrongLetterShowsLoss() {
        val word = target()
        val wrong = rule.activity.getString(R.string.alphabet).first { letter ->
            letter != word.first() && rule.onAllNodesWithText(letter.toString())
                .filter(hasClickAction()).fetchSemanticsNodes().isNotEmpty()
        }
        rule.onAllNodesWithText(wrong.toString()).filter(hasClickAction()).onFirst().performClick()
        rule.onNodeWithText(rule.activity.getString(R.string.loss, wrong.toString(), word.first().toString()))
            .assertIsDisplayed()
    }
}
