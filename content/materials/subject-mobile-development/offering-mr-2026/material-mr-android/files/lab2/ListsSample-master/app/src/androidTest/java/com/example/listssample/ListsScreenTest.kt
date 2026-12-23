package com.example.listssample

import android.content.pm.ActivityInfo
import android.content.res.Configuration
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ListsScreenTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()

    private fun text(id: Int) = compose.activity.getString(id)
    private fun add(label: String) {
        compose.onNode(hasSetTextAction()).performTextInput(label)
        compose.onNodeWithContentDescription(text(R.string.add_item)).performClick()
    }

    @Test fun bulkSelectionIsIdempotentAndCanBeCleared() {
        add("Первый")
        add("Второй")
        repeat(2) { compose.onNodeWithText(text(R.string.select_all)).performClick() }
        compose.onNodeWithText("Первый").assertIsOn()
        compose.onNodeWithText("Второй").assertIsOn()
        compose.onNodeWithText(text(R.string.clear_selection)).performClick()
        compose.onNodeWithText("Первый").assertIsOff()
        compose.onNodeWithText("Второй").assertIsOff()
        compose.onNodeWithText(text(R.string.show_selected)).performClick()
        compose.onNodeWithText(text(R.string.nothing_selected)).assertIsDisplayed()
    }

    @Test fun snackbarContainsOnlySelectedItemsAndWhitespaceCannotBeAdded() {
        compose.onNodeWithContentDescription(text(R.string.add_item)).assertIsNotEnabled()
        compose.onNode(hasSetTextAction()).performTextInput("   ")
        compose.onNodeWithContentDescription(text(R.string.add_item)).assertIsNotEnabled()
        compose.onNode(hasSetTextAction()).performTextClearance()
        add("  Первый  ")
        add("Второй")
        compose.onNodeWithText("Первый").performClick()
        compose.onNodeWithText(text(R.string.show_selected)).performClick()
        compose.onNodeWithText(compose.activity.getString(R.string.selected_items, "Первый")).assertIsDisplayed()
    }

    @Test fun rotationAndRecreationPreserveItemsSelectionAndDraft() {
        add("Первый")
        compose.onNodeWithText("Первый").performClick()
        compose.onNode(hasSetTextAction()).performTextInput("Черновик")
        compose.activityRule.scenario.onActivity { it.requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE }
        compose.waitUntil(10_000) {
            compose.activity.resources.configuration.orientation == Configuration.ORIENTATION_LANDSCAPE
        }
        compose.onNodeWithText("Первый").assertIsOn()
        compose.onNode(hasSetTextAction()).assertTextContains("Черновик")
        compose.onNodeWithText(text(R.string.add_item)).assertExists()
        compose.activityRule.scenario.onActivity { it.requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_PORTRAIT }
        compose.waitUntil(10_000) {
            compose.activity.resources.configuration.orientation == Configuration.ORIENTATION_PORTRAIT
        }
        compose.activityRule.scenario.recreate()
        compose.onNodeWithText("Первый").assertIsOn()
        compose.onNode(hasSetTextAction()).assertTextContains("Черновик")
        compose.onNodeWithText(text(R.string.add_symbol)).assertExists()
    }
}
