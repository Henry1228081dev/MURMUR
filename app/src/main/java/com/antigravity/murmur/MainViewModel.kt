package com.antigravity.murmur

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.antigravity.murmur.ai.MurmurAiManager
import com.antigravity.murmur.ai.transcription.ParakeetTranscriptionEngine
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class MainViewModel(application: Application) : AndroidViewModel(application) {

    private val aiManager = MurmurAiManager(application)
    private val transcriptionEngine = ParakeetTranscriptionEngine(application)

    init {
        // Initialize the built-in Llama model on startup
        viewModelScope.launch {
            try {
                aiManager.initializeBuiltInModel()
            } catch (e: Exception) {
                // Log initialization error
            }
        }
    }

    private val _isRecording = MutableStateFlow(false)
    val isRecording: StateFlow<Boolean> = _isRecording.asStateFlow()

    val transcription: StateFlow<String> = transcriptionEngine.transcription

    private val _polishedText = MutableStateFlow("")
    val polishedText: StateFlow<String> = _polishedText.asStateFlow()

    private val _chatResponse = MutableStateFlow("")
    val chatResponse: StateFlow<String> = _chatResponse.asStateFlow()

    fun toggleRecording() {
        if (_isRecording.value) {
            transcriptionEngine.stopRecording()
            _isRecording.value = false
        } else {
            transcriptionEngine.startRecording()
            _isRecording.value = true
        }
    }

    fun polishTranscript() {
        viewModelScope.launch {
            val currentText = transcription.value
            if (currentText.isNotEmpty()) {
                val polished = aiManager.polishText(currentText)
                _polishedText.value = polished
            }
        }
    }

    fun askQuestion(question: String) {
        viewModelScope.launch {
            val currentText = transcription.value
            if (currentText.isNotEmpty()) {
                val response = aiManager.interrogate(currentText, question)
                _chatResponse.value = response
            }
        }
    }
}
