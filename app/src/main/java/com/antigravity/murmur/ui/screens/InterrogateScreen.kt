package com.antigravity.murmur.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.ArrowUpward
import androidx.compose.material.icons.filled.Tune
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.antigravity.murmur.ui.theme.MurmurPrimary

@Composable
fun InterrogateScreen(
    viewModel: com.antigravity.murmur.MainViewModel,
    onNavigateBack: () -> Unit
) {
    val sageDark = Color(0xFF2C362B)
    val sageDeep = Color(0xFF1A211A)
    
    var query by remember { mutableStateOf("") }
    val chatResponse by viewModel.chatResponse.collectAsState()
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(sageDark)
            .padding(top = 48.dp)
    ) {
        // Top Nav
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 24.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            IconButton(
                onClick = onNavigateBack,
                modifier = Modifier
                    .size(40.dp)
                    .clip(CircleShape)
                    .background(sageDeep)
                    .border(1.dp, Color.White.copy(alpha = 0.05f), CircleShape)
            ) {
                Icon(Icons.Default.ArrowBack, contentDescription = null, tint = Color.White.copy(alpha = 0.7f))
            }
            Spacer(modifier = Modifier.width(12.dp))
            Column {
                Text(
                    text = "INTERROGATE",
                    color = Color.White.copy(alpha = 0.5f),
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 2.sp
                )
                Text(
                    text = "Strategic Roadmap v2.mp3",
                    color = Color.White.copy(alpha = 0.9f),
                    fontSize = 14.sp,
                )
            }
            Spacer(modifier = Modifier.weight(1f))
            IconButton(
                onClick = { /* Tune */ },
                modifier = Modifier
                    .size(40.dp)
                    .clip(CircleShape)
                    .background(sageDeep)
                    .border(1.dp, Color.White.copy(alpha = 0.05f), CircleShape)
            ) {
                Icon(Icons.Default.Tune, contentDescription = null, tint = Color.White.copy(alpha = 0.7f))
            }
        }

        // Chat Viewport
        Box(
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .padding(16.dp)
                .clip(RoundedCornerShape(16.dp))
                .background(sageDeep)
                .padding(24.dp)
        ) {
            LazyColumn(verticalArrangement = Arrangement.spacedBy(32.dp)) {
                item {
                    SystemMessage(
                        label = "LOCAL RAG AGENT ACTIVE",
                        text = "Local indexing complete. 4,200 tokens processed via Llama 3 (8B). I am ready to analyze the transcript for specific details."
                    )
                }
                item {
                    UserMessage(text = "What was the main goal discussed in the third quarter review section?")
                }
                item {
                    AIMessage(
                        label = "ANALYSIS RESPONSE",
                        text = "The primary objective discussed was the migration to local-first infrastructure.\n\nKey drivers cited:\n• Zero-latency UI response.\n• Full data ownership for enterprise clients.\n• Reduction in cloud compute costs by 40%."
                    )
                }
            }
        }

        // Footer Input
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 24.dp),
            horizontalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.Center,
                verticalAlignment = Alignment.CenterVertically
            ) {
                SuggestionChip("SUMMARY")
                Spacer(modifier = Modifier.width(8.dp))
                SuggestionChip("ACTION ITEMS")
                Spacer(modifier = Modifier.width(8.dp))
                SuggestionChip("TIMELINES")
            }
            
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(64.dp)
                    .clip(CircleShape)
                    .background(sageDeep.copy(alpha = 0.5f))
                    .padding(horizontal = 32.dp),
                contentAlignment = Alignment.CenterStart
            ) {
                BasicTextField(
                    value = query,
                    onValueChange = { query = it },
                    modifier = Modifier.fillMaxWidth(),
                    textStyle = TextStyle(color = Color.White, fontFamily = FontFamily.Monospace, fontSize = 14.sp),
                    decorationBox = { innerTextField ->
                        if (query.isEmpty()) {
                            Text("Ask your transcript anything...", color = Color.White.copy(alpha = 0.2f), fontSize = 14.sp, fontFamily = FontFamily.Monospace)
                        }
                        innerTextField()
                    }
                )
                
                Box(
                    modifier = Modifier
                        .align(Alignment.CenterEnd)
                        .size(40.dp)
                        .clip(CircleShape)
                        .background(MurmurPrimary)
                        .clickable { viewModel.askQuestion(query) },
                    contentAlignment = Alignment.Center
                ) {
                    Icon(Icons.Default.ArrowUpward, contentDescription = null, tint = Color.White)
                }
            }
        }
    }
}

@Composable
fun SystemMessage(label: String, text: String) {
    Column {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(modifier = Modifier.size(6.dp).background(MurmurPrimary, CircleShape))
            Spacer(modifier = Modifier.width(8.dp))
            Text(label, color = MurmurPrimary, fontSize = 10.sp, fontWeight = FontWeight.Black)
        }
        Text(text, color = Color.White.copy(alpha = 0.8f), fontSize = 14.sp, fontFamily = FontFamily.Monospace, modifier = Modifier.padding(top = 8.dp))
    }
}

@Composable
fun UserMessage(text: String) {
    Column(horizontalAlignment = Alignment.End, modifier = Modifier.fillMaxWidth()) {
        Text("YOU", color = Color.White.copy(alpha = 0.4f), fontSize = 10.sp, fontWeight = FontWeight.Bold)
        Box(
            modifier = Modifier
                .padding(top = 8.dp)
                .background(Color.White.copy(alpha = 0.05f), RoundedCornerShape(8.dp))
                .border(1.dp, Color.White.copy(alpha = 0.1f), RoundedCornerShape(8.dp))
                .padding(12.dp)
        ) {
            Text(text, color = Color.White.copy(alpha = 0.9f), fontSize = 14.sp, fontFamily = FontFamily.Monospace)
        }
    }
}

@Composable
fun AIMessage(label: String, text: String) {
    Column {
        Text(label, color = MurmurPrimary, fontSize = 10.sp, fontWeight = FontWeight.Black)
        Text(text, color = Color.White.copy(alpha = 0.8f), fontSize = 14.sp, fontFamily = FontFamily.Monospace, modifier = Modifier.padding(top = 8.dp))
    }
}

@Composable
fun SuggestionChip(text: String) {
    Box(
        modifier = Modifier
            .background(Color.White.copy(alpha = 0.05f), CircleShape)
            .border(1.dp, Color.White.copy(alpha = 0.1f), CircleShape)
            .padding(horizontal = 12.dp, vertical = 6.dp)
    ) {
        Text(text, color = Color.White.copy(alpha = 0.4f), fontSize = 10.sp, fontWeight = FontWeight.Bold)
    }
}

import androidx.compose.foundation.text.BasicTextField
import androidx.compose.ui.text.TextStyle
