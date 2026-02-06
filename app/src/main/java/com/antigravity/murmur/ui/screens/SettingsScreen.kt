package com.antigravity.murmur.ui.screens

import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBackIosNew
import androidx.compose.material.icons.filled.ArrowForward
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.ShieldLock
import androidx.compose.material.icons.filled.Fingerprint
import androidx.compose.material.icons.filled.Psychology
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.antigravity.murmur.ui.theme.MurmurPrimary

@Composable
fun SettingsScreen(onNavigateBack: () -> Unit) {
    val backgroundDark = Color(0xFF23150F)
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(backgroundDark)
            .verticalScroll(rememberScrollState())
    ) {
        // App Bar
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 48.dp, bottom = 16.dp, start = 16.dp, end = 16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            IconButton(onClick = onNavigateBack) {
                Icon(Icons.Default.ArrowBackIosNew, contentDescription = null, tint = Color.White)
            }
            Text(
                "Appearance & Intelligence",
                modifier = Modifier.weight(1f),
                textAlign = androidx.compose.ui.text.style.TextAlign.Center,
                color = Color.White,
                fontWeight = FontWeight.Bold,
                fontSize = 18.sp
            )
            Spacer(modifier = Modifier.width(48.dp)) // Offset for back button
        }

        // Theme Selection
        SectionHeader(title = "Select your Ink", badge = "DEFAULT ACTIVE")
        
        Row(
            modifier = Modifier
                .padding(16.dp)
                .fillMaxWidth()
                .background(Color.Black.copy(alpha = 0.2f), RoundedCornerShape(16.dp))
                .padding(24.dp),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            ThemeSwatch(color = Color(0xFFC0C0C0), label = "SILVER", isActive = true)
            ThemeSwatch(color = Color(0xFFCC7722), label = "OCHRE")
            ThemeSwatch(color = Color(0xFF4169E1), label = "ROYAL")
            ThemeSwatch(color = Color(0xFFDC143C), label = "CRIMSON")
        }

        // Advantages
        SectionHeader(title = "The Live Ink Advantage")
        
        AdvantageCard(
            icon = Icons.Default.ShieldLock,
            title = "Sovereign Data",
            description = "Your voice never leaves the device. Local-first AI ensures total privacy without sacrificing intelligence."
        )
        AdvantageCard(
            icon = Icons.Default.Fingerprint,
            title = "Tactile Cognition",
            description = "A UI designed for deep focus. Interact with your thoughts through a physical, letterpress-inspired interface."
        )
        AdvantageCard(
            icon = Icons.Default.Psychology,
            title = "Second Brain",
            description = "Seamlessly export to your knowledge graph. Built-in hooks for Obsidian, Notion, and Logseq."
        )
        
        Spacer(modifier = Modifier.height(32.dp))
    }
}

@Composable
fun SectionHeader(title: String, badge: String? = null) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 24.dp, vertical = 24.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Text(title, color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
        if (badge != null) {
            Box(
                modifier = Modifier
                    .background(MurmurPrimary.copy(alpha = 0.1f), CircleShape)
                    .padding(horizontal = 12.dp, vertical = 4.dp)
            ) {
                Text(badge, color = MurmurPrimary, fontSize = 10.sp, fontWeight = FontWeight.Black)
            }
        }
    }
}

@Composable
fun ThemeSwatch(color: Color, label: String, isActive: Boolean = false) {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Box(
            modifier = Modifier
                .size(48.dp)
                .clip(CircleShape)
                .background(color)
                .border(2.dp, if (isActive) MurmurPrimary else Color.Transparent, CircleShape)
                .padding(2.dp)
                .border(2.dp, if (isActive) Color(0xFF23150F) else Color.Transparent, CircleShape)
        )
        Spacer(modifier = Modifier.height(8.dp))
        Text(
            label,
            color = Color.White.copy(alpha = if (isActive) 0.6f else 0.4f),
            fontSize = 10.sp,
            fontWeight = FontWeight.Bold
        )
    }
}

@Composable
fun AdvantageCard(icon: ImageVector, title: String, description: String) {
    Box(
        modifier = Modifier
            .padding(horizontal = 16.dp, vertical = 8.dp)
            .fillMaxWidth()
            .background(Color(0xFF2D1B14), RoundedCornerShape(16.dp))
            .border(1.dp, Color.White.copy(alpha = 0.05f), RoundedCornerShape(16.dp))
            .padding(24.dp)
    ) {
        Column {
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Box(
                    modifier = Modifier
                        .size(48.dp)
                        .background(MurmurPrimary.copy(alpha = 0.1f), CircleShape),
                    contentAlignment = Alignment.Center
                ) {
                    Icon(icon, contentDescription = null, tint = MurmurPrimary, modifier = Modifier.size(32.dp))
                }
                Icon(Icons.Default.Info, contentDescription = null, tint = Color.White.copy(alpha = 0.2f))
            }
            Spacer(modifier = Modifier.height(16.dp))
            Text(title, color = Color.White, fontSize = 18.sp, fontWeight = FontWeight.Bold)
            Spacer(modifier = Modifier.height(8.dp))
            Text(description, color = Color(0xFFCEA08D), fontSize = 14.sp, lineHeight = 20.sp)
            Spacer(modifier = Modifier.height(16.dp))
            Divider(color = Color.White.copy(alpha = 0.05f))
            Spacer(modifier = Modifier.height(16.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.End,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text("Learn More", color = MurmurPrimary, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                Spacer(modifier = Modifier.width(4.dp))
                Icon(Icons.Default.ArrowForward, contentDescription = null, tint = MurmurPrimary, modifier = Modifier.size(16.dp))
            }
        }
    }
}
