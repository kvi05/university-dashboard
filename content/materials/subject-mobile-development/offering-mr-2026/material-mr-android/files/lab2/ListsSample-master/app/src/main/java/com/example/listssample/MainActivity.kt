package com.example.listssample

import android.content.res.Configuration
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.listSaver
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import com.example.listssample.ui.theme.ListsSampleTheme
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { ListsSampleTheme { AdaptiveCheckboxListScreen() } }
    }
}

data class CheckboxItem(val label: String, val isChecked: Boolean = false)

// Bundle-compatible values preserve both labels and selection across Activity recreation.
private val ItemsSaver = listSaver<List<CheckboxItem>, Any>(
    save = { items -> items.flatMap { listOf(it.label, it.isChecked) } },
    restore = { values -> values.chunked(2).map { CheckboxItem(it[0] as String, it[1] as Boolean) } }
)

@Composable
fun AdaptiveCheckboxListScreen(modifier: Modifier = Modifier) {
    var items by rememberSaveable(stateSaver = ItemsSaver) { mutableStateOf(emptyList<CheckboxItem>()) }
    var input by rememberSaveable { mutableStateOf("") }
    val landscape = LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE
    val snackbar = remember { SnackbarHostState() }
    val scope = rememberCoroutineScope()
    val context = LocalContext.current
    val keyboard = LocalSoftwareKeyboardController.current

    val addItem: () -> Unit = {
        val label = input.trim()
        if (label.isNotEmpty()) {
            items = items + CheckboxItem(label)
            input = ""
            keyboard?.hide()
        }
    }
    val toggleItem: (Int, Boolean) -> Unit = { index, checked ->
        items = items.mapIndexed { i, item -> if (i == index) item.copy(isChecked = checked) else item }
    }
    val selectAll: () -> Unit = {
        items = items.map { it.copy(isChecked = true) }
        keyboard?.hide()
    }
    val clearSelection: () -> Unit = {
        items = items.map { it.copy(isChecked = false) }
        keyboard?.hide()
    }
    val showSelection: () -> Unit = {
        keyboard?.hide()
        val selected = items.filter { it.isChecked }.joinToString(", ") { it.label }
        val message = if (selected.isEmpty()) context.getString(R.string.nothing_selected)
            else context.getString(R.string.selected_items, selected)
        // Replace the previous message so repeated presses always show the current selection.
        snackbar.currentSnackbarData?.dismiss()
        scope.launch { snackbar.showSnackbar(message, withDismissAction = true, duration = SnackbarDuration.Long) }
    }

    Scaffold(
        modifier = modifier.fillMaxSize(),
        snackbarHost = { SnackbarHost(snackbar) }
    ) { padding ->
        Column(
            Modifier.fillMaxSize().padding(padding).consumeWindowInsets(padding).imePadding().padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            ItemInput(input, { input = it }, addItem, landscape)
            if (landscape) {
                Row(Modifier.weight(1f), horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                    ItemList(items, toggleItem, Modifier.weight(1f).fillMaxHeight())
                    ActionButtons(selectAll, clearSelection, showSelection, Modifier.weight(1f))
                }
            } else {
                ItemList(items, toggleItem, Modifier.weight(1f).fillMaxWidth())
                ActionButtons(selectAll, clearSelection, showSelection)
            }
        }
    }
}

@Composable
private fun ItemInput(value: String, onChange: (String) -> Unit, onAdd: () -> Unit, landscape: Boolean) {
    val addDescription = stringResource(R.string.add_item)
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        OutlinedTextField(
            value = value,
            onValueChange = onChange,
            label = { Text(stringResource(R.string.item_name)) },
            singleLine = true,
            modifier = Modifier.weight(1f)
        )
        Button(
            onClick = onAdd,
            enabled = value.isNotBlank(),
            modifier = Modifier.semantics { contentDescription = addDescription }
        ) {
            Text(stringResource(if (landscape) R.string.add_item else R.string.add_symbol))
        }
    }
}

@Composable
private fun ItemList(items: List<CheckboxItem>, onToggle: (Int, Boolean) -> Unit, modifier: Modifier = Modifier) {
    Surface(modifier, shape = MaterialTheme.shapes.small, color = MaterialTheme.colorScheme.surfaceContainer) {
        if (items.isEmpty()) {
            Box(Modifier.fillMaxSize().padding(16.dp), contentAlignment = Alignment.Center) {
                Text(stringResource(R.string.empty_list))
            }
        } else {
            LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(vertical = 4.dp)) {
                itemsIndexed(items) { index, item ->
                    Row(
                        Modifier.fillMaxWidth()
                            .toggleable(value = item.isChecked, role = Role.Checkbox, onValueChange = { onToggle(index, it) })
                            .padding(horizontal = 12.dp, vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Checkbox(checked = item.isChecked, onCheckedChange = null)
                        Spacer(Modifier.width(12.dp))
                        Text(item.label, modifier = Modifier.weight(1f))
                    }
                }
            }
        }
    }
}

@Composable
private fun ActionButtons(selectAll: () -> Unit, clear: () -> Unit, show: () -> Unit, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Button(onClick = selectAll, modifier = Modifier.fillMaxWidth()) { Text(stringResource(R.string.select_all)) }
        Button(onClick = clear, modifier = Modifier.fillMaxWidth()) { Text(stringResource(R.string.clear_selection)) }
        Button(onClick = show, modifier = Modifier.fillMaxWidth()) { Text(stringResource(R.string.show_selected)) }
    }
}

@Preview(showBackground = true, widthDp = 360, heightDp = 640)
@Preview(showBackground = true, widthDp = 800, heightDp = 360)
@Composable
private fun ListPreview() {
    ListsSampleTheme { AdaptiveCheckboxListScreen() }
}
