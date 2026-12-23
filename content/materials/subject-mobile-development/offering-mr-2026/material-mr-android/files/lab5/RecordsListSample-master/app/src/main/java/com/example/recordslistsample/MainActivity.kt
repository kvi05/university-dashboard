package com.example.recordslistsample

import android.content.Context
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import com.example.recordslistsample.ui.theme.RecordsListSampleTheme
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            RecordsListSampleTheme {
                Scaffold(modifier = Modifier.fillMaxSize()) { innerPadding ->
                    RecordsList(
                        modifier = Modifier.padding(innerPadding),
                        applicationContext
                    )
                }
            }
        }
    }
}

@Composable
fun RecordsList(modifier: Modifier = Modifier, context: Context) {
    val database = AppDatabase.getInstance(context)
    val gameResultDao = database.gameResultDao()
    val repository = GameRepository(gameResultDao)
    var records by remember { mutableStateOf<List<DataRecord>>(emptyList()) }

    // РАЗДЕЛИЛИ поля: одно для имени, другое для счета
    var playerName by remember { mutableStateOf("") }
    var score by remember { mutableStateOf("") }

    LaunchedEffect(Unit) {
        repository.getSortedList().collect {
            records = it
        }
    }

    Column(
        modifier = modifier.fillMaxSize().imePadding().navigationBarsPadding()
    ) {
        // Поле для имени игрока
        Row(modifier = modifier.fillMaxWidth()) {
            OutlinedTextField(
                value = playerName,
                onValueChange = { playerName = it },
                label = { Text("Имя игрока") }
            )
        }

        // Поле для счета
        Row(modifier = modifier.fillMaxWidth()) {
            OutlinedTextField(
                value = score,
                onValueChange = { score = it },
                label = { Text("Счет") }
            )
        }

        // Кнопка добавления
        Row(modifier = modifier.fillMaxWidth()) {
            Button(onClick = {
                val scoreValue = score.toIntOrNull()
                // Используем playerName для имени и score для счета
                if (playerName.isNotEmpty() && scoreValue != null) {
                    CoroutineScope(Dispatchers.IO).launch {
                        repository.addGameResult(playerName, scoreValue)
                    }
                    // Очищаем оба поля только один раз
                    playerName = ""
                    score = ""
                }
            }) {
                Text("Добавить")
            }
        }

        // Список рекордов
        LazyColumn(modifier = modifier.fillMaxSize()) {
            items(records) { record ->
                Text(
                    text = "${record.playerName}: ${record.score}",
                    modifier = Modifier.padding(8.dp)
                )
            }
        }
    }
}