package com.antigravity.murmur

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.antigravity.murmur.ui.screens.InterrogateScreen
import com.antigravity.murmur.ui.screens.LiveInkScreen
import com.antigravity.murmur.ui.screens.SettingsScreen
import com.antigravity.murmur.ui.theme.MurmurTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MurmurTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    MurmurApp()
                }
            }
        }
    }
}

@Composable
fun MurmurApp(viewModel: MainViewModel = androidx.lifecycle.viewmodel.compose.viewModel()) {
    val navController = rememberNavController()
    NavHost(navController = navController, startDestination = "live_ink") {
        composable("live_ink") { 
            LiveInkScreen(
                viewModel = viewModel,
                onNavigateToInterrogate = { navController.navigate("interrogate") },
                onNavigateToSettings = { navController.navigate("settings") }
            ) 
        }
        composable("interrogate") { 
            InterrogateScreen(
                viewModel = viewModel,
                onNavigateBack = { navController.popBackStack() }
            ) 
        }
        composable("settings") { 
            SettingsScreen(
                onNavigateBack = { navController.popBackStack() }
            ) 
        }
    }
}
