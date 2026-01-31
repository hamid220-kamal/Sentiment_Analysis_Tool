export class VoiceCommander {
    constructor(onTextRecognized, onVolumeFactor) {
        this.recognition = null;
        this.audioContext = null;
        this.analyser = null;
        this.microphone = null;
        this.onTextRecognized = onTextRecognized;
        this.onVolumeFactor = onVolumeFactor;

        this.isListening = false;

        this.initSpeech();
    }

    initSpeech() {
        if ('webkitSpeechRecognition' in window) {
            this.recognition = new webkitSpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = true;
            this.recognition.lang = 'en-US';

            this.recognition.onstart = () => {
                this.isListening = true;
                this.initAudio(); // Start audio viz when listening starts
            };

            this.recognition.onend = () => {
                this.isListening = false;
                this.stopAudio();
            };

            this.recognition.onresult = (event) => {
                let transcript = '';
                for (let i = event.resultIndex; i < event.results.length; ++i) {
                    transcript += event.results[i][0].transcript;
                }
                if (this.onTextRecognized) {
                    this.onTextRecognized(transcript, event.results[event.resultIndex].isFinal);
                }
            };
        } else {
            console.warn("Web Speech API not supported");
        }
    }

    async initAudio() {
        if (this.audioContext) return;

        try {
            this.audioContext = new (window.AudioContext || window.webkitAudioContext)();
            this.analyser = this.audioContext.createAnalyser();
            this.analyser.fftSize = 256;

            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            this.microphone = this.audioContext.createMediaStreamSource(stream);
            this.microphone.connect(this.analyser);

            this.analyzeAudioLoop();
        } catch (e) {
            console.error("Audio Access Denied", e);
        }
    }

    stopAudio() {
        if (this.audioContext) {
            this.audioContext.close();
            this.audioContext = null;
        }
    }

    analyzeAudioLoop() {
        if (!this.isListening || !this.analyser) return;

        const dataArray = new Uint8Array(this.analyser.frequencyBinCount);
        this.analyser.getByteFrequencyData(dataArray);

        // Calculate average volume
        let sum = 0;
        for (let i = 0; i < dataArray.length; i++) {
            sum += dataArray[i];
        }
        const average = sum / dataArray.length;

        // Normalize 0-1
        const volumeFactor = average / 128.0;

        if (this.onVolumeFactor) {
            this.onVolumeFactor(volumeFactor);
        }

        requestAnimationFrame(() => this.analyzeAudioLoop());
    }

    start() {
        if (this.recognition) this.recognition.start();
    }

    stop() {
        if (this.recognition) this.recognition.stop();
    }
}
