package com.example.mysupercalc

import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.navigation.NavController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.example.mysupercalc.ui.theme.MySuperCalcTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            MySuperCalcTheme {
                Scaffold(modifier = Modifier.fillMaxSize()) { innerPadding ->
                    CompCalc(modifier = Modifier.padding(innerPadding))
                }
            }
        }
    }
}

@Composable
fun CompCalc(modifier: Modifier = Modifier) {
    val navController = rememberNavController()
    NavHost(navController = navController, startDestination = "main") {
        composable("main") {
            CalcMain(navController, modifier)
        }
        composable("result/{res}") { entry ->
            CalcResult(entry.arguments?.getString("res").orEmpty(), navController, modifier)
        }
    }
}

@Composable
fun CalcResult(result: String, navController: NavController, modifier: Modifier = Modifier) {
    Column(
        modifier = modifier.fillMaxSize().imePadding()
            .verticalScroll(rememberScrollState()).padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(24.dp)
    ) {
        Text(stringResource(R.string.result_title), style = MaterialTheme.typography.headlineMedium)
        Text(result, style = MaterialTheme.typography.headlineLarge)
        Button(onClick = { navController.popBackStack() }, modifier = Modifier.fillMaxWidth()) {
            Text(stringResource(R.string.back))
        }
    }
}

@Composable
fun CalcMain(navController: NavController, modifier: Modifier = Modifier) {
    var operand1 by rememberSaveable { mutableStateOf("0") }
    var operand2 by rememberSaveable { mutableStateOf("0") }
    var error by rememberSaveable { mutableStateOf<CalculationError?>(null) }

    fun calculate(operation: Operation) {
        val calculation = calculateOperands(operand1, operand2, operation)
        error = calculation.error
        calculation.value?.let { result ->
            navController.navigate("result/${Uri.encode(result.toString())}")
        }
    }

    Column(
        modifier = modifier.fillMaxSize().imePadding()
            .verticalScroll(rememberScrollState()).padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Text(stringResource(R.string.calculator_title), style = MaterialTheme.typography.headlineMedium)
        OutlinedTextField(
            value = operand1,
            onValueChange = { operand1 = it; error = null },
            label = { Text(stringResource(R.string.operand_one)) },
            isError = error == CalculationError.INVALID_FIRST,
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
            singleLine = true,
            modifier = Modifier.fillMaxWidth()
        )
        OutlinedTextField(
            value = operand2,
            onValueChange = { operand2 = it; error = null },
            label = { Text(stringResource(R.string.operand_two)) },
            isError = error == CalculationError.INVALID_SECOND || error == CalculationError.DIVISION_BY_ZERO,
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
            singleLine = true,
            modifier = Modifier.fillMaxWidth()
        )
        Text(stringResource(R.string.input_hint), style = MaterialTheme.typography.bodySmall)
        error?.let {
            val message = when (it) {
                CalculationError.INVALID_FIRST -> R.string.invalid_first
                CalculationError.INVALID_SECOND -> R.string.invalid_second
                CalculationError.DIVISION_BY_ZERO -> R.string.division_by_zero
                CalculationError.NON_FINITE_RESULT -> R.string.non_finite_result
            }
            Text(stringResource(message), color = MaterialTheme.colorScheme.error)
        }
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Button(onClick = { calculate(Operation.ADD) }, modifier = Modifier.weight(1f)) {
                Text(stringResource(R.string.add))
            }
            Button(onClick = { calculate(Operation.SUBTRACT) }, modifier = Modifier.weight(1f)) {
                Text(stringResource(R.string.subtract))
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Button(onClick = { calculate(Operation.MULTIPLY) }, modifier = Modifier.weight(1f)) {
                Text(stringResource(R.string.multiply))
            }
            Button(onClick = { calculate(Operation.DIVIDE) }, modifier = Modifier.weight(1f)) {
                Text(stringResource(R.string.divide))
            }
        }
    }
}
