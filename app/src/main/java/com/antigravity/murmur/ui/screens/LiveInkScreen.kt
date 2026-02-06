package com.antigravity.murmur.ui.screens

import androidx.compose.animation.*
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.antigravity.murmur.ui.theme.MurmurPrimary
import com.antigravity.murmur.ui.theme.ParchmentDark

@Composable
fun LiveInkScreen(
    viewModel: com.antigravity.murmur.MainViewModel,
    onNavigateToInterrogate: () -> Unit,
    onNavigateToSettings: () -> Unit
) {
    val isRecording by viewModel.isRecording.collectAsState()
    val transcriptionText by viewModel.transcription.collectAsState()

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .padding(top = 48.dp)
    ) {
        // Status Header
        HeaderSection()

        // Main Transcription View
        Box(
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .padding(horizontal = 24.dp, vertical = 24.dp)
                .clip(RoundedCornerShape(16.dp))
                .background(ParchmentDark)
                .border(1.dp, Color.White.copy(alpha = 0.05f), RoundedCornerShape(16.dp))
                .letterpressInsetShadow()
                .padding(32.dp)
        ) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .verticalScroll(rememberScrollState())
            ) {
                Text(
                    text = buildAnnotatedString {
                        withStyle(style = SpanStyle(color = Color.White.copy(alpha = 0.9f))) {
                            append("The ")
                        }
                        withStyle(style = SpanStyle(color = MurmurPrimary, fontWeight = FontWeight.Bold)) {
                            append("local-intelligence")
                        }
                        withStyle(style = SpanStyle(color = Color.White.copy(alpha = 0.9f))) {
                            append(" engine is now processing audio in real-time. ")
                        }
                        append("Unlike cloud solutions, every syllable is rendered directly on your silicon.\n\n")
                        
                        withStyle(style = SpanStyle(color = Color.White.copy(alpha = 0.5f))) {
                            append("The tactile ink is generated using ")
                            withStyle(style = SpanStyle(color = MurmurPrimary, fontWeight = FontWeight.Bold)) {
                                append("on-device")
                            }
                            append(" synthesis. We ensure total ")
                            withStyle(style = SpanStyle(color = MurmurPrimary, fontWeight = FontWeight.Bold)) {
                                append("privacy")
                            }
                            append(" by never allowing data to leave the physical perimeter of this device.")
                        }
                    },
                    fontSize = 24.sp,
                    lineHeight = 36.sp,
                    fontFamily = FontFamily.SansSerif
                )
                
                // Cursor blink
                Spacer(modifier = Modifier.height(8.dp))
                Box(
                    modifier = Modifier
                        .width(2.dp)
                        .height(32.dp)
                        .background(MurmurPrimary)
                )
            }
        }

        // Stats Footer
        SignalIntegritySection()

        // Action Bar
        ActionBar(
            isRecording = isRecording,
            onRecordClick = { viewModel.toggleRecording() },
            onCopyClick = { /* Copy action */ },
            onSettingsClick = onNavigateToSettings,
            onInterrogateClick = onNavigateToInterrogate
        )
    }
}

@Composable
fun HeaderSection() {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 24.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(
                modifier = Modifier
                    .size(8.dp)
                    .background(MurmurPrimary, CircleShape)
            )
            Spacer(modifier = Modifier.width(8.dp))
            Text(
                text = "STATUS: READY",
                color = Color.White.copy(alpha = 0.5f),
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 2.sp
            )
        }

        Row(
            modifier = Modifier
                .clip(CircleShape)
                .background(Color.Black.copy(alpha = 0.4f))
                .border(1.dp, Color.White.copy(alpha = 0.05f), CircleShape)
                .padding(horizontal = 12.dp, py = 4.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "ENGINE: ",
                color = Color.White.copy(alpha = 0.5f),
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold
            )
            Text(
                text = "PARAKEET_V3_LOCAL",
                color = Color.White,
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold
            )
            Spacer(modifier = Modifier.width(8.dp))
            Divider(modifier = Modifier.height(12.dp).width(1.dp), color = Color.White.copy(alpha = 0.1f))
            Spacer(modifier = Modifier.width(8.dp))
            Text(
                text = "12MS",
                color = MurmurPrimary,
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold
            )
        }
    }
}

@Composable
fun ActionBar(
    isRecording: Boolean,
    onRecordClick: () -> Unit,
    onCopyClick: () -> Unit,
    onSettingsClick: () -> Unit,
    onInterrogateClick: () -> Unit
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 24.dp, vertical = 32.dp),
        horizontalArrangement = Arrangement.spacedBy(16.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        // Copy Button
        ActionButton(icon = Icons.Default.ContentCopy, onClick = onCopyClick)

        // Record Button
        Button(
            onClick = onRecordClick,
            modifier = Modifier
                .weight(1f)
                .height(56.dp)
                .letterpressRaisedShadow(),
            colors = ButtonDefaults.buttonColors(containerColor = MurmurPrimary),
            shape = RoundedCornerShape(28.dp)
        ) {
            Icon(if (isRecording) Icons.Default.Stop else Icons.Default.Mic, contentDescription = null, tint = Color.White)
            Spacer(modifier = Modifier.width(8.dp))
            Text(
                text = if (isRecording) "STOP RECORDING" else "START RECORDING",
                color = Color.White,
                fontWeight = FontWeight.Bold,
                fontSize = 18.sp
            )
        }

        // Settings Button
        ActionButton(icon = Icons.Default.Settings, onClick = onSettingsClick)
    }
}

@Composable
fun ActionButton(icon: ImageVector, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .size(56.dp)
            .clip(CircleShape)
            .background(ParchmentDark)
            .border(1.dp, Color.White.copy(alpha = 0.05f), CircleShape)
            .clickable { onClick() }
            .letterpressRaisedShadow(),
        contentAlignment = Alignment.Center
    ) {
        Icon(icon, contentDescription = null, tint = Color.White.copy(alpha = 0.5f))
    }
}

@Composable
fun SignalIntegritySection() {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 24.dp)
            .background(Color.Black.copy(alpha = 0.2f), RoundedCornerShape(8.dp))
            .border(1.dp, Color.White.copy(alpha = 0.05f), RoundedCornerShape(8.dp))
            .padding(16.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "SIGNAL INTEGRITY",
                color = Color.White.copy(alpha = 0.5f),
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold
            )
            Text(
                text = "88%",
                color = MurmurPrimary,
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold
            )
        }
        Spacer(modifier = Modifier.height(12.dp))
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(6.dp)
                .background(Color.Black.copy(alpha = 0.4f), CircleShape)
        ) {
            Box(
                modifier = Modifier
                    .fillMaxWidth(0.88f)
                    .fillMaxHeight()
                    .background(MurmurPrimary, CircleShape)
            )
        }
    }
}

// Letterpress shadow emulation
fun Modifier.letterpressInsetShadow() = this.then(
    Modifier.drawWithContent {
        drawContent()
        // Simple dark top-left shadow
        drawRect(
            brush = Brush.verticalGradient(
                colors = listOf(Color.Black.copy(alpha = 0.4f), Color.Transparent),
                startY = 0f,
                endY = 40f
            )
        )
        drawRect(
            brush = Brush.horizontalGradient(
                colors = listOf(Color.Black.copy(alpha = 0.4f), Color.Transparent),
                startX = 0f,
                endX = 40f
            )
        )
    }
)

fun Modifier.letterpressRaisedShadow() = this.then(
    Modifier.drawWithContent {
        drawContent()
        // Simple light top-left edge
        drawLine(
            color = Color.White.copy(alpha = 0.05f),
            start = Offset(0f, 0f),
            end = Offset(size.width, 0f),
            strokeWidth = 2f
        )
    }
)
