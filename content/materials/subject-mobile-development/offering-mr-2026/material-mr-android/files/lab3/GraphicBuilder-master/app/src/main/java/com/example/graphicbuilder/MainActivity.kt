package com.example.graphicbuilder

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.example.graphicbuilder.ui.theme.GraphicBuilderTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            GraphicBuilderTheme {
                Scaffold(modifier = Modifier.fillMaxSize()) { padding ->
                    MainPage(Modifier.padding(padding))
                }
            }
        }
    }
}

@Composable
fun MainPage(modifier: Modifier = Modifier) {
    var minInput by rememberSaveable { mutableStateOf("-3") }
    var maxInput by rememberSaveable { mutableStateOf("3") }
    var appliedMin by rememberSaveable { mutableStateOf("-3") }
    var appliedMax by rememberSaveable { mutableStateOf("3") }
    var error by rememberSaveable { mutableStateOf(false) }
    val range = remember(appliedMin, appliedMax) { GraphRange.parse(appliedMin, appliedMax)!! }
    Column(
        modifier.fillMaxSize().imePadding().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text(stringResource(R.string.title), style = MaterialTheme.typography.headlineSmall)
        Text(stringResource(R.string.formula), style = MaterialTheme.typography.titleLarge)
        FunctionGraph(range, Modifier.fillMaxWidth().height(360.dp))
        Text(stringResource(R.string.range_summary,
            formatNumber(range.min), formatNumber(range.max),
            formatNumber(range.yMin), formatNumber(range.yMax)))
        if (range.min > 0 || range.max < 0) {
            Text(stringResource(R.string.axes_at_edge), style = MaterialTheme.typography.bodySmall)
        }
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            OutlinedTextField(minInput, { minInput = it; error = false },
                modifier = Modifier.weight(1f), label = { Text(stringResource(R.string.min_x)) },
                singleLine = true, isError = error,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Text))
            OutlinedTextField(maxInput, { maxInput = it; error = false },
                modifier = Modifier.weight(1f), label = { Text(stringResource(R.string.max_x)) },
                singleLine = true, isError = error,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Text))
        }
        if (error) Text(stringResource(R.string.invalid_range), color = MaterialTheme.colorScheme.error)
        Button(onClick = {
            if (GraphRange.parse(minInput, maxInput) == null) error = true
            else { appliedMin = minInput; appliedMax = maxInput; error = false }
        }, modifier = Modifier.fillMaxWidth()) { Text(stringResource(R.string.draw)) }
    }
}

@Composable
private fun FunctionGraph(range: GraphRange, modifier: Modifier = Modifier) {
    val xLabel = stringResource(R.string.axis_x)
    val yLabel = stringResource(R.string.axis_y)
    val description = stringResource(R.string.graph_description)
    Canvas(modifier.background(Color(0xFFF8FAFC)).semantics { contentDescription = description }) {
        val left = 64.dp.toPx()
        val right = size.width - 26.dp.toPx()
        val top = 28.dp.toPx()
        val bottom = size.height - 44.dp.toPx()
        if (right <= left || bottom <= top) return@Canvas
        val width = right - left
        val height = bottom - top
        fun px(x: Double) = left + ((x - range.min) / (range.max - range.min)).toFloat() * width
        fun py(y: Double) = bottom - ((y - range.yMin) / (range.yMax - range.yMin)).toFloat() * height
        val axisX = when { range.min > 0 -> left; range.max < 0 -> right; else -> px(0.0) }
        val axisY = when { range.yMin > 0 -> bottom; range.yMax < 0 -> top; else -> py(0.0) }
        val ink = Color(0xFF334155)
        val paint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
            color = android.graphics.Color.rgb(51, 65, 85)
            textSize = 10.dp.toPx()
        }
        fun label(text: String, x: Float, y: Float, align: android.graphics.Paint.Align) {
            paint.textAlign = align
            drawContext.canvas.nativeCanvas.drawText(text, x, y, paint)
        }
        // Independent scales map the requested X and resulting Y ranges to the plot rectangle.
        for (i in 0..4) {
            val t = i / 4.0
            val x = range.min + (range.max - range.min) * t
            val y = range.yMin + (range.yMax - range.yMin) * t
            val sx = left + width * t.toFloat()
            val sy = bottom - height * t.toFloat()
            drawLine(Color(0xFFE2E8F0), Offset(sx, top), Offset(sx, bottom))
            drawLine(Color(0xFFE2E8F0), Offset(left, sy), Offset(right, sy))
            drawLine(ink, Offset(sx, axisY - 4.dp.toPx()), Offset(sx, axisY + 4.dp.toPx()))
            drawLine(ink, Offset(axisX - 4.dp.toPx(), sy), Offset(axisX + 4.dp.toPx(), sy))
            val textY = if (axisY < top + 22.dp.toPx()) axisY + 18.dp.toPx() else axisY + 20.dp.toPx()
            label(formatNumber(x), sx, textY, android.graphics.Paint.Align.CENTER)
            val labelsOnLeft = axisX < (left + right) / 2
            label(formatNumber(y), axisX + (if (labelsOnLeft) -7 else 7).dp.toPx(), sy - 5.dp.toPx(),
                if (labelsOnLeft) android.graphics.Paint.Align.RIGHT else android.graphics.Paint.Align.LEFT)
        }
        val endX = right + 12.dp.toPx()
        val endY = top - 12.dp.toPx()
        drawLine(ink, Offset(left, axisY), Offset(endX, axisY), 1.5.dp.toPx())
        drawLine(ink, Offset(axisX, bottom), Offset(axisX, endY), 1.5.dp.toPx())
        for (direction in listOf(-1, 1)) {
            drawLine(ink, Offset(endX, axisY), Offset(endX - 7.dp.toPx(), axisY + direction * 4.dp.toPx()), 1.5.dp.toPx())
            drawLine(ink, Offset(axisX, endY), Offset(axisX + direction * 4.dp.toPx(), endY + 7.dp.toPx()), 1.5.dp.toPx())
        }
        label(xLabel, endX, axisY - 9.dp.toPx(), android.graphics.Paint.Align.CENTER)
        label(yLabel, axisX - 10.dp.toPx(), top - 14.dp.toPx(), android.graphics.Paint.Align.RIGHT)
        val path = Path()
        val samples = width.toInt().coerceIn(200, 2000)
        for (i in 0..samples) {
            val x = range.min + (range.max - range.min) * (i.toDouble() / samples)
            val sx = px(x)
            val sy = py(cubic(x))
            if (i == 0) path.moveTo(sx, sy) else path.lineTo(sx, sy)
        }
        clipRect(left, top, right, bottom) {
            drawPath(path, Color(0xFF2563EB), style = Stroke(width = 2.5.dp.toPx()))
        }
    }
}

