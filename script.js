const form = document.getElementById("askForm");
const questionInput = document.getElementById("question");
const statusText = document.getElementById("status");
const answerBox = document.getElementById("answer");
const answerPanel = document.getElementById("answerPanel");
const askButton = form.querySelector("button");
const voiceHint = document.getElementById("voiceHint");
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

let recognition;
let isListening = false;
let isAsking = false;
let shouldListenForWakeWord = true;
let waitingForCommand = false;
let restartTimer;

function setStatus(message) {
    statusText.textContent = message;
}

function setListening(listening) {
    isListening = listening;
    document.body.classList.toggle("listening", listening);
}

function setVoiceActive(active) {
    document.body.classList.toggle("voice-active", active);
}

function stopSpeaking() {
    if ("speechSynthesis" in window) {
        speechSynthesis.cancel();
    }
    setVoiceActive(false);
}

function listenForWakeWord() {
    if (!SpeechRecognition || !shouldListenForWakeWord || isAsking || isListening) {
        return;
    }

    window.clearTimeout(restartTimer);
    try {
        recognition.start();
    } catch (error) {
        // A recognition session can take a moment to close before it can restart.
        restartTimer = window.setTimeout(listenForWakeWord, 500);
    }
}

function resumeWakeWordListening() {
    shouldListenForWakeWord = true;
    waitingForCommand = false;
    restartTimer = window.setTimeout(listenForWakeWord, 350);
}

function pauseWakeWordListening() {
    shouldListenForWakeWord = false;
    waitingForCommand = false;
    window.clearTimeout(restartTimer);

    if (recognition && isListening) {
        recognition.stop();
    }
}

function speakAnswer(answer) {
    if (!("speechSynthesis" in window)) {
        setStatus("SAY 'HEY JARVIS'");
        resumeWakeWordListening();
        return;
    }

    stopSpeaking();
    setVoiceActive(true);

    const speech = new SpeechSynthesisUtterance(answer);
    speech.lang = /[\u0900-\u097F]/.test(answer) ? "hi-IN" : "en-IN";
    speech.rate = 1;
    speech.onend = () => {
        setVoiceActive(false);
        setStatus("SAY 'HEY JARVIS'");
        resumeWakeWordListening();
    };
    speech.onerror = () => {
        setVoiceActive(false);
        setStatus("SAY 'HEY JARVIS'");
        resumeWakeWordListening();
    };
    speechSynthesis.speak(speech);
}

function getCommandAfterWakeWord(transcript) {
    const englishMatch = transcript.match(/(?:^|\s)(?:hey\s+)?jarvis\b[\s,!.:;-]*(.*)$/i);
    const hindiMatch = transcript.match(/(?:^|\s)जार्विस[\s,!.:;-]*(.*)$/i);
    const match = englishMatch || hindiMatch;

    return match ? match[1].trim() : null;
}

async function askJarvis(question) {
    if (!question || isAsking) {
        return;
    }

    pauseWakeWordListening();
    isAsking = true;
    questionInput.value = question;
    setStatus("THINKING...");
    answerBox.textContent = "";
    answerPanel.hidden = true;
    askButton.disabled = true;

    try {
        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ question })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Server error");
        }

        if (!data.answer) {
            throw new Error("JARVIS returned an empty answer");
        }

        answerBox.textContent = data.answer;
        answerPanel.hidden = false;
        setStatus("SPEAKING...");
        speakAnswer(data.answer);
    } catch (error) {
        setStatus("ERROR");
        answerBox.textContent = error.message;
        answerPanel.hidden = false;
        resumeWakeWordListening();
    } finally {
        isAsking = false;
        askButton.disabled = false;
    }
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const question = questionInput.value.trim();
    if (!question) {
        questionInput.focus();
        return;
    }

    stopSpeaking();
    await askJarvis(question);
});

if (!window.isSecureContext) {
    shouldListenForWakeWord = false;
    setStatus("VOICE NEEDS HTTPS");
    voiceHint.textContent = "Open JARVIS using an HTTPS link to use voice on this device.";
} else if (!SpeechRecognition) {
    voiceHint.textContent = "Always-on voice is not supported in this browser. Try Chrome or Edge.";
} else {
    recognition = new SpeechRecognition();
    recognition.lang = "hi-IN";
    recognition.continuous = true;
    recognition.interimResults = false;

    recognition.onstart = () => {
        setListening(true);
        setStatus(waitingForCommand ? "LISTENING FOR COMMAND..." : "SAY 'HEY JARVIS'");
        voiceHint.textContent = waitingForCommand
            ? "Yes? Tell me what you need."
            : "Say “Hey Jarvis” to wake me up.";
    };

    recognition.onspeechstart = () => {
        setVoiceActive(true);
    };

    recognition.onspeechend = () => {
        setVoiceActive(false);
    };

    recognition.onresult = (event) => {
        for (let index = event.resultIndex; index < event.results.length; index += 1) {
            if (!event.results[index].isFinal) {
                continue;
            }

            const transcript = event.results[index][0].transcript.trim();
            const commandInSameSentence = getCommandAfterWakeWord(transcript);

            if (commandInSameSentence !== null) {
                if (commandInSameSentence) {
                    askJarvis(commandInSameSentence);
                    return;
                }

                waitingForCommand = true;
                setStatus("LISTENING FOR COMMAND...");
                voiceHint.textContent = "Yes? Tell me what you need.";
                continue;
            }

            if (waitingForCommand) {
                askJarvis(transcript);
                return;
            }
        }
    };

    recognition.onerror = (event) => {
        const messages = {
            "not-allowed": "Allow microphone access in the browser address bar, then refresh the page.",
            "audio-capture": "No microphone was found.",
            "network": "Voice recognition needs an internet connection."
        };

        if (event.error === "no-speech") {
            setVoiceActive(false);
            return;
        }

        setVoiceActive(false);
        setStatus("VOICE ERROR");
        voiceHint.textContent = messages[event.error] || "Voice input could not start. Please refresh and try again.";

        if (event.error === "not-allowed" || event.error === "audio-capture") {
            shouldListenForWakeWord = false;
        }
    };

    recognition.onend = () => {
        setListening(false);
        setVoiceActive(false);
        if (shouldListenForWakeWord && !isAsking) {
            restartTimer = window.setTimeout(listenForWakeWord, 300);
        }
    };

    // Starts as soon as the page loads. The browser will request microphone access once.
    listenForWakeWord();
}
