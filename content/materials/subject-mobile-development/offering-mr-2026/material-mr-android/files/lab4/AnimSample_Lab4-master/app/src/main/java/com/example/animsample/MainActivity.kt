package com.example.animsample

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringArrayResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import com.example.animsample.ui.theme.AnimSampleTheme
import kotlinx.coroutines.delay

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { AnimSampleTheme { GameFunc() } }
    }
}

@Composable
fun GameFunc() {
    val words = stringArrayResource(R.array.words)
    val alphabet = stringResource(R.string.alphabet)
    var word by rememberSaveable { mutableStateOf(words.random()) }
    var entered by rememberSaveable { mutableStateOf("") }
    var mistake by rememberSaveable { mutableStateOf<String?>(null) }
    val game = WordGame(word, entered, mistake?.firstOrNull())
    var letters by remember { mutableStateOf(game.field(alphabet)) }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var resumed by remember { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    DisposableEffect(lifecycle) {
        val observer = LifecycleEventObserver { _, _ ->
            resumed = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    LaunchedEffect(word, entered, mistake, resumed) {
        if (game.status == GameStatus.PLAYING && resumed) {
            letters = game.field(alphabet)
            while (true) {
                delay(1600)
                letters = game.field(alphabet)
            }
        }
    }
    fun restart() {
        word = words.filter { it != word }.randomOrNull() ?: words.first()
        entered = ""
        mistake = null
        letters = WordGame(word).field(alphabet)
    }

    Scaffold { insets ->
        Column(
            Modifier.fillMaxSize().padding(insets).verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp, vertical = 16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            Text(stringResource(R.string.app_name), style = MaterialTheme.typography.headlineLarge,
                fontWeight = FontWeight.Bold)
            Text(stringResource(R.string.rules), style = MaterialTheme.typography.bodyMedium)
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(stringResource(R.string.target_word), style = MaterialTheme.typography.labelLarge)
                    Text(word, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                    Text(stringResource(R.string.progress, entered.length, word.length))
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        word.indices.forEach { index ->
                            Surface(
                                modifier = Modifier.weight(1f).height(48.dp),
                                shape = RoundedCornerShape(8.dp),
                                color = if (index < entered.length) MaterialTheme.colorScheme.primaryContainer
                                    else MaterialTheme.colorScheme.surfaceVariant
                            ) {
                                Box(contentAlignment = Alignment.Center) {
                                    Text(entered.getOrNull(index)?.toString() ?: stringResource(R.string.empty_cell),
                                        style = MaterialTheme.typography.titleLarge)
                                }
                            }
                        }
                    }
                }
            }
            Text(stringResource(R.string.field_title), style = MaterialTheme.typography.titleMedium)
            Surface(shape = RoundedCornerShape(20.dp), color = MaterialTheme.colorScheme.surfaceVariant) {
                Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    repeat(4) { row ->
                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                            repeat(3) { column ->
                                val letter = letters[row * 3 + column]
                                Box(Modifier.weight(1f).height(56.dp)) {
                                    if (letter != null && game.status == GameStatus.PLAYING) {
                                        FilledTonalButton(
                                            onClick = {
                                                val next = game.select(letter)
                                                entered = next.entered
                                                mistake = next.mistake?.toString()
                                                letters = next.field(alphabet)
                                            },
                                            modifier = Modifier.fillMaxSize(),
                                            shape = RoundedCornerShape(14.dp)
                                        ) {
                                            Text(letter.toString(), style = MaterialTheme.typography.headlineSmall)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            when (game.status) {
                GameStatus.PLAYING -> Text(stringResource(R.string.wait_hint), style = MaterialTheme.typography.bodySmall)
                GameStatus.WON -> Text(stringResource(R.string.win), color = MaterialTheme.colorScheme.primary,
                    style = MaterialTheme.typography.titleLarge)
                GameStatus.LOST -> Text(stringResource(R.string.loss, mistake.orEmpty(), word[entered.length].toString()),
                    color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.titleMedium)
            }
            Button(onClick = { restart() }, modifier = Modifier.fillMaxWidth()) {
                Text(stringResource(if (game.status == GameStatus.PLAYING) R.string.restart else R.string.next_game))
            }
        }
    }
}

