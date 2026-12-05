const form = document.getElementById("askForm");
const questionInput = document.getElementById("question");
const statusText = document.getElementById("status");
const answerBox = document.getElementById("answer");
const answerPanel = document.getElementById("answerPanel");
const askButton = form.querySelector("button");
const voiceHint = document.getElementById("voiceHint");
const chatAllowance = document.getElementById("chatAllowance");
const showAuthButton = document.getElementById("showAuthButton");
const authModal = document.getElementById("authModal");
const closeAuthButton = document.getElementById("closeAuthButton");
const authForm = document.getElementById("authForm");
const authEmail = document.getElementById("authEmail");
const authPassword = document.getElementById("authPassword");
const authMessage = document.getElementById("authMessage");
const loginButton = document.getElementById("loginButton");
const installButton = document.getElementById("installButton");
const voiceLanguage = document.getElementById("voiceLanguage");
const voiceStyle = document.getElementById("voiceStyle");
const missionButton = document.getElementById("missionButton");
const missionStatus = document.getElementById("missionStatus");
//const loginButton = document.getElementsById("loginButton");
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

let recognition;
let isListening = false;
let isAsking = false;
let shouldListenForWakeWord = true;
let waitingForCommand = false;
let restartTimer;
let isAuthenticated = false;
let guestChatsRemaining = 10;
let deferredInstallPrompt;
let armorMissionEnabled = false;
let missionHistory = [];
const MAX_MISSION_TURNS = 12;

function restoreVoicePreferences() {
    const savedLanguage = localStorage.getItem("jarvis-voice-language");
    const savedStyle = localStorage.getItem("jarvis-voice-style");
    if (savedLanguage && [...voiceLanguage.options].some((option) => option.value === savedLanguage)) {
        voiceLanguage.value = savedLanguage;
    }
    if (savedStyle && [...voiceStyle.options].some((option) => option.value === savedStyle)) {
        voiceStyle.value = savedStyle;
    }
    if (recognition) {
        recognition.lang = voiceLanguage.value;
    }
}

function setStatus(message) {
    statusText.textContent = message;
}

function setArmorMission(enabled) {
    armorMissionEnabled = enabled;
    missionHistory = [];
    document.body.classList.toggle("armor-mission", enabled);
    missionButton.textContent = enabled ? "End mission" : "Start mission";
    missionStatus.textContent = enabled
        ? "Online — armor systems ready. Tell JARVIS your mission objective."
        : "Offline — start an original high-tech mission.";
    if (enabled) {
        setStatus("ARMOR PROTOCOL READY");
    }
}

function rememberMissionTurn(role, content) {
    missionHistory.push({ role, content });
    missionHistory = missionHistory.slice(-MAX_MISSION_TURNS);
}

function updateChatControls() {
    const requiresAuth = !isAuthenticated && guestChatsRemaining <= 0;
    questionInput.disabled = requiresAuth;
    askButton.disabled = isAsking || requiresAuth;
}

function setChatAccess(access) {
    if (!access) {
        return;
    }

    isAuthenticated = Boolean(access.authenticated);
    if (isAuthenticated) {
        chatAllowance.textContent = `Logged in as ${access.email}`;
        showAuthButton.textContent = "Logout";
    } else {
        guestChatsRemaining = Number(access.guest_chats_remaining ?? guestChatsRemaining);
        const limit = Number(access.guest_chat_limit ?? 10);
        chatAllowance.textContent = `${guestChatsRemaining} of ${limit} free chats remaining`;
        showAuthButton.textContent = "Sign up / Login";
    }
    updateChatControls();
}

function showAuthModal(message) {
    authMessage.textContent = message || "Create an account or log in to continue chatting.";
    authModal.hidden = false;
    pauseWakeWordListening();
    authEmail.focus();
}

function hideAuthModal() {
    authModal.hidden = true;
    if (!isAsking) {
        resumeWakeWordListening();
    }
}

async function loadAuthStatus() {
    try {
        const response = await fetch("/auth/status");
        const data = await response.json();
        if (response.ok) {
            setChatAccess(data.access);
        }
    } catch (error) {
        chatAllowance.textContent = "Could not check chat access";
    }
}

function setUpAppInstall() {
    if ("serviceWorker" in navigator) {
        window.addEventListener("load", () => {
            navigator.serviceWorker.register("/service-worker.js").catch(() => {
                // The assistant still works online if offline support is unavailable.
            });
        });
    }

    window.addEventListener("beforeinstallprompt", (event) => {
        event.preventDefault();
        deferredInstallPrompt = event;
        installButton.hidden = false;
    });

    installButton.addEventListener("click", async () => {
        if (!deferredInstallPrompt) {
            return;
        }

        deferredInstallPrompt.prompt();
        await deferredInstallPrompt.userChoice;
        deferredInstallPrompt = undefined;
        installButton.hidden = true;
    });

    window.addEventListener("appinstalled", () => {
        deferredInstallPrompt = undefined;
        installButton.hidden = true;
    });
}

async function submitAuth(path) {
    const email = authEmail.value.trim();
    const password = authPassword.value;
    if (!email || !password) {
        authMessage.textContent = "Email aur password likho.";
        return;
    }

    try {
        const response = await fetch(path, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Account request failed");
        }
        setChatAccess(data.access);
        authPassword.value = "";
        hideAuthModal();
        setStatus("READY");
    } catch (error) {
        authMessage.textContent = error.message;
    }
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

function speechLocaleForAnswer(answer) {
    if (/[\u0900-\u097F]/.test(answer)) {
        return voiceLanguage.value === "mr-IN" ? "mr-IN" : "hi-IN";
    }
    return "en-IN";
}

function matchingBrowserVoice(locale) {
    if (!("speechSynthesis" in window)) {
        return null;
    }

    const languageCode = locale.split("-")[0].toLowerCase();
    return speechSynthesis.getVoices().find((voice) =>
        voice.lang.toLowerCase().startsWith(languageCode)
    ) || null;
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
    speech.lang = speechLocaleForAnswer(answer);
    speech.voice = matchingBrowserVoice(speech.lang);
    speech.rate = voiceStyle.value === "energetic" ? 1.15 : 1;
    speech.pitch = voiceStyle.value === "energetic" ? 1.08 : 1;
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

    if (!isAuthenticated && guestChatsRemaining <= 0) {
        showAuthModal("Your 10 free chats are complete. Sign in to continue.");
        return;
    }

    pauseWakeWordListening();
    isAsking = true;
    questionInput.value = question;
    setStatus("THINKING...");
    answerBox.textContent = "";
    answerPanel.hidden = true;
    updateChatControls();

    try {
        const missionRequest = armorMissionEnabled;
        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question,
                armor_mission: missionRequest,
                mission_history: missionRequest ? missionHistory : []
            })
        });

        const data = await response.json();

        if (!response.ok) {
            if (data.requires_auth) {
                setChatAccess(data.access);
                showAuthModal(data.error);
            }
            throw new Error(data.error || "Server error");
        }

        if (!data.answer) {
            throw new Error("JARVIS returned an empty answer");
        }

        answerBox.textContent = data.answer;
        answerPanel.hidden = false;
        if (missionRequest) {
            rememberMissionTurn("user", question);
            rememberMissionTurn("assistant", data.answer);
        }
        setChatAccess(data.access);
        setStatus("SPEAKING...");
        speakAnswer(data.answer);
    } catch (error) {
        setStatus("ERROR");
        answerBox.textContent = error.message;
        answerPanel.hidden = false;
        if (authModal.hidden) {
            resumeWakeWordListening();
        }
    } finally {
        isAsking = false;
        updateChatControls();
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

showAuthButton.addEventListener("click", async () => {
    if (isAuthenticated) {
        await fetch("/auth/logout", { method: "POST" });
        await loadAuthStatus();
        return;
    }
    showAuthModal();
});

closeAuthButton.addEventListener("click", hideAuthModal);

authForm.addEventListener("submit", (event) => {
    event.preventDefault();
    submitAuth("/auth/register");
});

loginButton.addEventListener("click", () => submitAuth("/auth/login"));

missionButton.addEventListener("click", () => {
    stopSpeaking();
    setArmorMission(!armorMissionEnabled);
    questionInput.focus();
});

voiceLanguage.addEventListener("change", () => {
    if (recognition && isListening) {
        recognition.stop();
    }
    if (recognition) {
        recognition.lang = voiceLanguage.value;
    }
    localStorage.setItem("jarvis-voice-language", voiceLanguage.value);
    voiceHint.textContent = `Voice language: ${voiceLanguage.options[voiceLanguage.selectedIndex].text}.`;
});

voiceStyle.addEventListener("change", () => {
    localStorage.setItem("jarvis-voice-style", voiceStyle.value);
    voiceHint.textContent = "Energetic assistant voice is active.";
});

if (!window.isSecureContext) {
    shouldListenForWakeWord = false;
    setStatus("VOICE NEEDS HTTPS");
    voiceHint.textContent = "Open JARVIS using an HTTPS link to use voice on this device.";
} else if (!SpeechRecognition) {
    voiceHint.textContent = "Always-on voice is not supported in this browser. Try Chrome or Edge.";
} else {
    recognition = new SpeechRecognition();
    recognition.lang = voiceLanguage.value;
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

restoreVoicePreferences();
loadAuthStatus();
setUpAppInstall();
