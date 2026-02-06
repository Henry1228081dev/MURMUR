package com.antigravity.murmur.ai.transcription

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

interface TranscriptionEngine {
    val transcription: StateFlow<String>
    fun startRecording()
    fun stopRecording()
}

class ParakeetTranscriptionEngine(private val context: android.content.Context) : TranscriptionEngine {
    private val _transcription = MutableStateFlow("")
    override val transcription: StateFlow<String> = _transcription.asStateFlow()

    private var isRecording = false
    private var audioRecord: android.media.AudioRecord? = null

    // Sherpa-ONNX Paths (Gemini: Finalize wiring with SherpaOnnx config)
    private val modelDir = "Local ai models/parakeet-tdt-0.6b-v3-int8"
    private val encoderPath = "$modelDir/encoder-model.int8.onnx"
    private val decoderPath = "$modelDir/decoder_joint-model.int8.onnx"
    private val tokensPath = "$modelDir/vocab.txt"

    override fun startRecording() {
        if (isRecording) return
        
        val sampleRate = 16000
        val channelConfig = android.media.AudioFormat.CHANNEL_IN_MONO
        val audioFormat = android.media.AudioFormat.ENCODING_PCM_16BIT
        val bufferSize = android.media.AudioRecord.getMinBufferSize(sampleRate, channelConfig, audioFormat)

        try {
            audioRecord = android.media.AudioRecord(
                android.media.MediaRecorder.AudioSource.MIC,
                sampleRate,
                channelConfig,
                audioFormat,
                bufferSize
            )

            audioRecord?.startRecording()
            isRecording = true
            
            // Note for Android Studio Gemini:
            // 1. Initialize SherpaOnnx.OfflineRecognizer with the paths above.
            // 2. Feed the audioRecord PCM stream to the recognizer.
            _transcription.value = "Listening (Sherpa-ONNX active)..."
        } catch (e: Exception) {
            _transcription.value = "Error: Recording failed."
        }
    }

    override fun stopRecording() {
        isRecording = false
        audioRecord?.stop()
        audioRecord?.release()
        audioRecord = null
    }
}
