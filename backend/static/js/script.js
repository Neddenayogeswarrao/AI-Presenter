// ==========================================================================
// AI Learning Presenter - Main Frontend Script
// ==========================================================================

let activeUser = null;
let currentProject = {
    id: null,
    filename: "",
    text: "",
    analysis: {},
    script: "",
    storyboard: [],
    audio: "",
    video: ""
};

let currentStep = 1;
let selectedDuration = "2"; // Default 2 minutes
let selectedFile = null;
let isRegistering = false;

document.addEventListener("DOMContentLoaded", () => {
    initApp();
    setupAuthListeners();
    setupUploadListeners();
    setupPipelineListeners();
    setupChatListeners();
    setupVoiceAssistantListeners();
    makeStepsClickable();
});

// ==========================================
// APPLICATION INITIALIZATION
// ==========================================
async function initApp() {
    try {
        const response = await fetch("/api/user");
        if (response.ok) {
            const data = await response.json();
            loginSuccess(data.user);
        } else {
            showAuthOverlay();
        }
    } catch (err) {
        showAuthOverlay();
    }
}

function showAuthOverlay() {
    document.getElementById("authOverlay").classList.add("active");
}

function hideAuthOverlay() {
    document.getElementById("authOverlay").classList.remove("active");
}

function loginSuccess(user) {
    activeUser = user;
    hideAuthOverlay();
    document.getElementById("usernameDisplay").textContent = user.username;
    document.getElementById("userAvatar").textContent = user.username.substring(0, 2).toUpperCase();
    loadHistory();
}

// ==========================================
// USER AUTHENTICATION
// ==========================================
function setupAuthListeners() {
    const authForm = document.getElementById("authForm");
    const authSwitchBtn = document.getElementById("authSwitchBtn");
    const authSubmitBtn = document.getElementById("authSubmitBtn");
    const authSwitchText = document.getElementById("authSwitchText");
    const authError = document.getElementById("authError");
    const logoutBtn = document.getElementById("logoutBtn");

    authSwitchBtn.addEventListener("click", () => {
        isRegistering = !isRegistering;
        authError.style.display = "none";
        
        if (isRegistering) {
            authSubmitBtn.textContent = "📝 Register New Account";
            authSwitchText.textContent = "Already have an account?";
            authSwitchBtn.textContent = "Login here";
        } else {
            authSubmitBtn.textContent = "🔓 Sign In";
            authSwitchText.textContent = "Don't have an account?";
            authSwitchBtn.textContent = "Register here";
        }
    });

    authForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        authError.style.display = "none";
        
        const username = document.getElementById("authUsername").value.trim();
        const password = document.getElementById("authPassword").value.trim();
        const endpoint = isRegistering ? "/api/register" : "/api/login";

        try {
            const response = await fetch(endpoint, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ username, password })
            });
            const data = await response.json();

            if (!response.ok) {
                authError.textContent = data.error || "Authentication failed.";
                authError.style.display = "block";
                return;
            }

            if (isRegistering) {
                // Auto login after registration
                isRegistering = false;
                authSubmitBtn.textContent = "🔓 Sign In";
                authSwitchText.textContent = "Don't have an account?";
                authSwitchBtn.textContent = "Register here";
                document.getElementById("authPassword").value = "";
                authError.textContent = "Registration successful! Please log in.";
                authError.style.color = "var(--color-success)";
                authError.style.display = "block";
            } else {
                loginSuccess(data.user);
            }
        } catch (err) {
            authError.textContent = "Failed to connect to the server.";
            authError.style.display = "block";
        }
    });

    logoutBtn.addEventListener("click", async () => {
        await fetch("/api/logout", { method: "POST" });
        activeUser = null;
        document.getElementById("historyList").innerHTML = "";
        showAuthOverlay();
    });
}

// ==========================================
// HISTORY MANAGEMENT
// ==========================================
async function loadHistory() {
    try {
        const response = await fetch("/api/history");
        if (!response.ok) return;
        
        const data = await response.json();
        const historyList = document.getElementById("historyList");
        historyList.innerHTML = "";

        if (data.projects.length === 0) {
            historyList.innerHTML = `<li style="padding: 12px; font-size: 0.8rem; color: var(--text-muted); text-align: center;">No saved projects.</li>`;
            return;
        }

        data.projects.forEach(p => {
            const date = new Date(p.created_at).toLocaleDateString(undefined, {
                month: 'short', day: 'numeric', hour: '2-digit', minute:'2-digit'
            });
            const li = document.createElement("li");
            li.className = "history-item";
            li.innerHTML = `
                <span class="file-name">${p.filename}</span>
                <span class="time-stamp">${date}</span>
            `;
            li.addEventListener("click", () => loadProject(p.id));
            historyList.appendChild(li);
        });
    } catch (err) {
        console.error("Failed to load project history", err);
    }
}

async function loadProject(projectId) {
    try {
        const response = await fetch(`/api/history/${projectId}`);
        if (!response.ok) return;

        const data = await response.json();
        const p = data.project;

        // Restore State
        currentProject = p;
        
        // Show results directly on Screen 4
        navigateToStep(4);
        document.getElementById("compilationLogger").style.display = "none";
        
        const resultsPanel = document.getElementById("compilationResults");
        resultsPanel.style.display = "block";

        // Bind players
        document.getElementById("outputVideo").src = p.video;
        const outputAudio = document.getElementById("outputAudio");
        if (outputAudio) {
            outputAudio.src = p.audio;
        }

        // Set active item styling in sidebar
        const items = document.querySelectorAll(".history-item");
        items.forEach(el => el.classList.remove("active"));
        // Find which item got clicked by looking at lists
        loadHistoryActiveState(projectId);

    } catch (err) {
        alert("Error loading past project: " + err.message);
    }
}

function loadHistoryActiveState(projectId) {
    // Add active styling selector helper
    const historyList = document.getElementById("historyList");
    // Just dynamic style check simple fallback
}

let maxStepReached = 1;

function makeStepsClickable() {
    for (let i = 1; i <= 4; i++) {
        const indicator = document.getElementById(`stepInd${i}`);
        if (indicator) {
            indicator.style.cursor = "pointer";
            indicator.addEventListener("click", () => {
                if (i <= maxStepReached) {
                    navigateToStep(i);
                }
            });
        }
    }
}

function navigateToStep(stepNum) {
    currentStep = stepNum;
    maxStepReached = Math.max(maxStepReached, stepNum);
    
    // Toggle active panels
    for (let i = 1; i <= 4; i++) {
        const panel = document.getElementById(`panel${i}`);
        const indicator = document.getElementById(`stepInd${i}`);
        
        if (i === stepNum) {
            panel.classList.add("active");
            indicator.classList.add("active");
        } else {
            panel.classList.remove("active");
            indicator.classList.remove("active");
        }

        // Set completed states
        if (i < stepNum) {
            indicator.classList.add("completed");
        } else {
            indicator.classList.remove("completed");
        }
    }
}

function prevStep(stepNum) {
    navigateToStep(stepNum);
}

// ==========================================
// STEP 1: FILE UPLOAD
// ==========================================
function setupUploadListeners() {
    const dropzone = document.getElementById("dropzone");
    const fileInput = document.getElementById("fileInput");
    const selectedFileInfo = document.getElementById("selectedFileInfo");
    const durationOptions = document.querySelectorAll(".duration-option");

    dropzone.addEventListener("click", () => fileInput.click());
    
    dropzone.addEventListener("dragover", (e) => {
        e.preventDefault();
        dropzone.style.borderColor = "var(--color-accent)";
        dropzone.style.background = "rgba(99, 102, 241, 0.05)";
    });

    dropzone.addEventListener("dragleave", () => {
        dropzone.style.borderColor = "rgba(255, 255, 255, 0.15)";
        dropzone.style.background = "rgba(255, 255, 255, 0.01)";
    });

    dropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        dropzone.style.borderColor = "rgba(255, 255, 255, 0.15)";
        dropzone.style.background = "rgba(255, 255, 255, 0.01)";
        
        if (e.dataTransfer.files.length > 0) {
            selectedFile = e.dataTransfer.files[0];
            fileInput.files = e.dataTransfer.files;
            displaySelectedFile();
        }
    });

    fileInput.addEventListener("change", () => {
        if (fileInput.files.length > 0) {
            selectedFile = fileInput.files[0];
            displaySelectedFile();
        }
    });

    function displaySelectedFile() {
        selectedFileInfo.textContent = `📎 Selected File: ${selectedFile.name} (${(selectedFile.size/1024/1024).toFixed(2)} MB)`;
        selectedFileInfo.style.display = "block";
    }

    durationOptions.forEach(opt => {
        opt.addEventListener("click", () => {
            durationOptions.forEach(o => o.classList.remove("active"));
            opt.classList.add("active");
            selectedDuration = opt.getAttribute("data-duration");
        });
    });
}

// ==========================================
// MODULAR GENERATION PIPELINE FLOW
// ==========================================
function setupPipelineListeners() {
    const uploadForm = document.getElementById("uploadForm");
    const btnExtractNext = document.getElementById("btnExtractNext");
    const btnScriptNext = document.getElementById("btnScriptNext");
    const avatarModeRadios = document.querySelectorAll('input[name="avatar_mode"]');
    const customAvatarUpload = document.getElementById("customAvatarUpload");

    // Toggle avatar upload input box
    avatarModeRadios.forEach(radio => {
        radio.addEventListener("change", (e) => {
            if (e.target.value === "upload") {
                customAvatarUpload.style.display = "block";
            } else {
                customAvatarUpload.style.display = "none";
                document.getElementById("avatarFileInput").value = "";
            }
        });
    });

    // Step 1 Submit -> Run Text Extraction
    uploadForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        if (!selectedFile) {
            alert("Please select a document file first.");
            return;
        }

        const formData = new FormData();
        formData.append("file", selectedFile);

        showLoadingOverlay("Extracting raw text from document...");
        try {
            const response = await fetch("/api/extract", {
                method: "POST",
                body: formData
            });
            const data = await response.json();
            hideLoadingOverlay();

            if (!response.ok) {
                alert(data.error || "Failed to extract text.");
                return;
            }

            currentProject.filename = data.filename;
            currentProject.text = data.text;
            document.getElementById("extractedTextarea").value = data.text;
            
            // Navigate to step 2
            navigateToStep(2);
        } catch (err) {
            hideLoadingOverlay();
            alert("Network connection error extracting text.");
        }
    });

    // Step 2 Click -> Generate Analysis & Script
    btnExtractNext.addEventListener("click", async () => {
        const text = document.getElementById("extractedTextarea").value.trim();
        if (!text) {
            alert("Document content is empty.");
            return;
        }

        currentProject.text = text;

        showLoadingOverlay("AI is analyzing document & structuring teaching script...");
        try {
            const response = await fetch("/api/analyze", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    text: currentProject.text,
                    duration: selectedDuration
                })
            });
            const data = await response.json();
            hideLoadingOverlay();

            if (!response.ok) {
                alert(data.error || "Failed to analyze document.");
                return;
            }

            currentProject.analysis = data.analysis;
            currentProject.script = data.script;

            // Bind values
            document.getElementById("metaTitle").textContent = data.analysis.title || "Educational Course";
            document.getElementById("metaSubject").textContent = data.analysis.subject || "General";
            document.getElementById("metaDifficulty").textContent = data.analysis.difficulty || "Beginner";
            document.getElementById("metaTime").textContent = data.analysis.estimated_time || "10 mins";
            
            document.getElementById("scriptTextarea").value = data.script;

            // Navigate to step 3
            navigateToStep(3);
        } catch (err) {
            hideLoadingOverlay();
            alert("Network connection error generating script.");
        }
    });

    // Step 3 Click -> Automatically Generate Storyboard & Start Video compilation!
    btnScriptNext.addEventListener("click", async () => {
        const script = document.getElementById("scriptTextarea").value.trim();
        if (!script) {
            alert("Script is empty.");
            return;
        }

        currentProject.script = script;

        const avatarMode = document.querySelector('input[name="avatar_mode"]:checked').value;
        const avatarFile = document.getElementById("avatarFileInput").files[0];

        if (avatarMode === 'upload' && !avatarFile) {
            alert("Please choose a custom presenter video clip, or select auto-generation.");
            return;
        }

        showLoadingOverlay("AI is parsing script into presentation storyboard scenes...");
        let slides = null;
        try {
            const response = await fetch("/api/storyboard", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    script: currentProject.script,
                    duration: selectedDuration
                })
            });
            const data = await response.json();
            hideLoadingOverlay();

            if (!response.ok) {
                alert(data.error || "Failed to structure storyboard.");
                return;
            }

            slides = data.storyboard;
            currentProject.storyboard = slides;
        } catch (err) {
            hideLoadingOverlay();
            alert("Network connection error designing storyboard.");
            return;
        }

        // Navigate to Step 4 (progress panel)
        navigateToStep(4);
        document.getElementById("compilationResults").style.display = "none";
        const loggerPanel = document.getElementById("compilationLogger");
        loggerPanel.style.display = "block";

        // Setup logger steps
        const logContainer = document.getElementById("logContainer");
        logContainer.innerHTML = "";
        
        const pipelineSteps = [
            { id: "planner", desc: "Formulating course presentation structure" },
            { id: "voice", desc: "Synthesizing AI narrator vocal audios" },
            { id: "images", desc: "Generating high-definition vector educational graphics" },
            { id: "avatar", desc: "Synthesizing vector avatar mouth coordinates & lip-syncing" },
            { id: "video", desc: "Rendering slides, merging tracks, and compiling MP4" }
        ];

        pipelineSteps.forEach(step => {
            const div = document.createElement("div");
            div.className = "log-entry";
            div.id = `log-${step.id}`;
            div.innerHTML = `<span>⏳</span> ${step.desc}...`;
            logContainer.appendChild(div);
        });

        updateProgressStep("planner", "active", "Formulating course presentation structure");

        // Prepare multi-part request
        const formData = new FormData();
        formData.append("slides", JSON.stringify(slides));
        formData.append("filename", currentProject.filename);
        formData.append("text", currentProject.text);
        formData.append("analysis", JSON.stringify(currentProject.analysis));
        formData.append("script", currentProject.script);
        formData.append("avatar_mode", avatarMode);
        if (avatarMode === "upload" && avatarFile) {
            formData.append("avatar", avatarFile);
        }

        // Run sequential progress notifications simulation
        setTimeout(() => {
            updateProgressStep("planner", "done", "Presentation outline built.");
            updateProgressStep("voice", "active", "Generating narrations with Piper TTS");
        }, 3000);

        setTimeout(() => {
            updateProgressStep("voice", "done", "Vocal audio generated.");
            updateProgressStep("images", "active", "Fetching educational illustrations from Pollinations AI");
        }, 9000);

        setTimeout(() => {
            updateProgressStep("images", "done", "Images downloaded successfully.");
            updateProgressStep("avatar", "active", "Synthesizing vector presenter overlay");
        }, 16000);

        setTimeout(() => {
            updateProgressStep("avatar", "done", "Talking avatar clip generated.");
            updateProgressStep("video", "active", "Merging slide timings & compiling video with MoviePy (this may take a minute)");
        }, 22000);

        try {
            const response = await fetch("/api/generate_video", {
                method: "POST",
                body: formData
            });
            const data = await response.json();

            if (!response.ok) {
                updateProgressStep("video", "failed", `Error: ${data.error}`);
                alert("Compilation failed: " + data.error);
                return;
            }

            // Complete logger
            updateProgressStep("video", "done", "Final educational video successfully written!");
            document.getElementById("progressStatus").textContent = "Process completed!";
            
            // Wait 1s and show results
            setTimeout(() => {
                loggerPanel.style.display = "none";
                const resultsPanel = document.getElementById("compilationResults");
                resultsPanel.style.display = "grid";

                // Bind outputs
                document.getElementById("outputVideo").src = data.video;
                const outputAudio = document.getElementById("outputAudio");
                if (outputAudio) {
                    outputAudio.src = data.audio;
                }

                // Reload sidebar history to include this new project
                loadHistory();
            }, 1000);

        } catch (err) {
            updateProgressStep("video", "failed", "Network communication failed.");
            alert("Compilation network error.");
        }
    });

    // Script Audio Preview Listener
    const btnPreviewAudio = document.getElementById("btnPreviewAudio");
    const previewAudioContainer = document.getElementById("previewAudioContainer");
    const previewAudioPlayer = document.getElementById("previewAudioPlayer");
    const liveMouth = document.getElementById("liveMouthOverlay");

    let audioCtx = null;
    let analyser = null;
    let source = null;
    let animationId = null;

    function startMouthAnimation() {
        if (!audioCtx) {
            try {
                audioCtx = new (window.AudioContext || window.webkitAudioContext)();
                analyser = audioCtx.createAnalyser();
                analyser.fftSize = 128;
                source = audioCtx.createMediaElementSource(previewAudioPlayer);
                source.connect(analyser);
                analyser.connect(audioCtx.destination);
            } catch (e) {
                console.error("Web Audio API not supported or blocked", e);
                return;
            }
        }

        const bufferLength = analyser.frequencyBinCount;
        const dataArray = new Uint8Array(bufferLength);

        function updateMouth() {
            animationId = requestAnimationFrame(updateMouth);
            analyser.getByteFrequencyData(dataArray);

            let sum = 0;
            let count = 0;
            for (let i = 0; i < bufferLength; i++) {
                if (dataArray[i] > 0) {
                    sum += dataArray[i];
                    count++;
                }
            }
            const average = count > 0 ? (sum / count) : 0; // 0 to 255

            if (average > 25) { // threshold for speech presence
                liveMouth.style.display = "block";
                const scale = Math.min(1.0, (average - 25) / 100.0);
                liveMouth.style.height = (6 + scale * 24) + "px";
                liveMouth.style.width = (30 + scale * 10) + "px";
            } else {
                liveMouth.style.display = "none";
            }
        }
        
        if (animationId) cancelAnimationFrame(animationId);
        updateMouth();
    }

    previewAudioPlayer.addEventListener("play", () => {
        if (audioCtx && audioCtx.state === "suspended") {
            audioCtx.resume();
        }
        startMouthAnimation();
    });

    previewAudioPlayer.addEventListener("pause", () => {
        if (animationId) cancelAnimationFrame(animationId);
        liveMouth.style.display = "none";
    });

    previewAudioPlayer.addEventListener("ended", () => {
        if (animationId) cancelAnimationFrame(animationId);
        liveMouth.style.display = "none";
    });

    btnPreviewAudio.addEventListener("click", async () => {
        const script = document.getElementById("scriptTextarea").value.trim();
        if (!script) {
            alert("Script is empty. Please enter script text to preview.");
            return;
        }

        btnPreviewAudio.disabled = true;
        btnPreviewAudio.innerHTML = "⏳ Generating Preview...";
        
        try {
            const response = await fetch("/api/preview_audio", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ script: script })
            });
            const data = await response.json();
            btnPreviewAudio.disabled = false;
            btnPreviewAudio.innerHTML = "🔊 Preview Script Audio";

            if (!response.ok) {
                alert(data.error || "Failed to generate audio preview.");
                return;
            }

            previewAudioPlayer.src = data.audio;
            previewAudioContainer.style.display = "block";
            previewAudioPlayer.play();
        } catch (err) {
            btnPreviewAudio.disabled = false;
            btnPreviewAudio.innerHTML = "🔊 Preview Script Audio";
            alert("Error communicating with server: " + err.message);
        }
    });
}

function updateProgressStep(stepId, state, detailMessage) {
    const el = document.getElementById(`log-${stepId}`);
    if (!el) return;

    document.getElementById("progressStatus").textContent = detailMessage;

    if (state === "active") {
        el.className = "log-entry active";
        el.innerHTML = `<span class="log-icon-active"></span> ${detailMessage}...`;
    } else if (state === "done") {
        el.className = "log-entry completed";
        el.innerHTML = `<span class="log-icon-done"></span> ${detailMessage}`;
    } else if (state === "failed") {
        el.className = "log-entry";
        el.style.color = "var(--color-danger)";
        el.innerHTML = `❌ ${detailMessage}`;
    }
}

// ==========================================
// STORYBOARD CARDS RENDERING & EXTRACTION
// ==========================================
function renderStoryboardEditor(storyboard) {
    const board = document.getElementById("storyboardBoard");
    board.innerHTML = "";

    const layoutOptions = [
        { val: "hero", label: "Hero Center Title" },
        { val: "image_left", label: "Visual Left, Bullets Right" },
        { val: "image_right", label: "Bullets Left, Visual Right" },
        { val: "comparison", label: "Side-by-Side Comparison" },
        { val: "timeline", label: "Timeline Chronology" },
        { val: "process", label: "Step-by-step Process" },
        { val: "mindmap", label: "Circular Mindmap Diagram" }
    ];

    const animationOptions = [
        { val: "zoom_in", label: "Slow Zoom In (Ken Burns)" },
        { val: "zoom_out", label: "Slow Zoom Out" },
        { val: "pan_left", label: "Pan Left Camera Shift" },
        { val: "pan_right", label: "Pan Right Camera Shift" },
        { val: "fade", label: "Static Slide Fade" },
        { val: "pulse", label: "Oscillating Pulse Effect" }
    ];

    storyboard.forEach((slide, idx) => {
        const card = document.createElement("div");
        card.className = "slide-card";
        card.setAttribute("data-slide-index", idx);

        let bulletsHTML = "";
        // Ensure 4 bullets placeholders exist
        const bullets = slide.bullets || [];
        for (let b = 0; b < 4; b++) {
            bulletsHTML += `
                <input type="text" class="bullet-input" 
                       placeholder="Bullet Point ${b+1} (leave empty to skip)" 
                       value="${bullets[b] || ''}">
            `;
        }

        let layoutsHTML = layoutOptions.map(o => `
            <option value="${o.val}" ${slide.layout === o.val ? 'selected' : ''}>${o.label}</option>
        `).join("");

        let animationsHTML = animationOptions.map(o => `
            <option value="${o.val}" ${slide.animation === o.val ? 'selected' : ''}>${o.label}</option>
        `).join("");

        card.innerHTML = `
            <div class="slide-header">
                <span class="slide-badge">Slide ${idx+1}</span>
                <span style="font-size: 0.75rem; color: var(--text-muted);">Scene Configuration</span>
            </div>
            <div class="slide-inputs">
                <div class="slide-text-inputs">
                    <div class="form-group">
                        <label>Slide Title</label>
                        <input type="text" class="input-field slide-title-input" value="${slide.title || ''}">
                    </div>
                    <div class="form-group">
                        <label>Bullet Points (Max 4)</label>
                        <div class="bullets-container">
                            ${bulletsHTML}
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Vocal Narration Script (Single teaching statement)</label>
                        <textarea class="input-field slide-narration-input" rows="2" style="resize: vertical;">${slide.narration || ''}</textarea>
                    </div>
                </div>
                <div class="slide-visual-inputs">
                    <div class="form-group">
                        <label>Visual Prompt (Image generation context)</label>
                        <textarea class="input-field slide-visual-input" rows="3" style="resize: none;">${slide.visual || ''}</textarea>
                    </div>
                    <div class="form-group">
                        <label>Layout Template</label>
                        <select class="input-field slide-layout-select" style="background-color: #0c0b14;">
                            ${layoutsHTML}
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Ken Burns Animation</label>
                        <select class="input-field slide-animation-select" style="background-color: #0c0b14;">
                            ${animationsHTML}
                        </select>
                    </div>
                </div>
            </div>
        `;
        board.appendChild(card);
    });
}

function collectStoryboardSlides() {
    const cards = document.querySelectorAll(".slide-card");
    const slides = [];

    for (let card of cards) {
        const idx = parseInt(card.getAttribute("data-slide-index"));
        const title = card.querySelector(".slide-title-input").value.trim();
        
        if (!title) {
            alert(`Slide ${idx+1} title cannot be empty.`);
            return null;
        }

        const bulletInputs = card.querySelectorAll(".bullet-input");
        const bullets = [];
        bulletInputs.forEach(input => {
            const val = input.value.trim();
            if (val) bullets.push(val);
        });

        const narration = card.querySelector(".slide-narration-input").value.trim();
        const visual = card.querySelector(".slide-visual-input").value.trim();
        const layout = card.querySelector(".slide-layout-select").value;
        const animation = card.querySelector(".slide-animation-select").value;

        slides.push({
            scene: idx + 1,
            title,
            subtitle: "",
            bullets,
            narration,
            visual,
            layout,
            animation
        });
    }

    return slides;
}

// ==========================================
// CONTEXT-AWARE AI CHATBOT WIDGET
// ==========================================
function setupChatListeners() {
    const chatTrigger = document.getElementById("chatTrigger");
    const chatDrawer = document.getElementById("chatDrawer");
    const chatClose = document.getElementById("chatClose");
    const chatInput = document.getElementById("chatInput");
    const chatSend = document.getElementById("chatSend");
    const chatMessages = document.getElementById("chatMessages");

    chatTrigger.addEventListener("click", () => {
        chatDrawer.classList.toggle("active");
        if (chatDrawer.classList.contains("active")) {
            chatInput.focus();
        }
    });

    chatClose.addEventListener("click", () => {
        chatDrawer.classList.remove("active");
    });

    async function sendChatMessage() {
        const msg = chatInput.value.trim();
        if (!msg) return;

        // Append User bubble
        appendChatBubble("user", msg);
        chatInput.value = "";

        // Determine context (use current project extracted text, script, or fallback)
        const context = currentProject.text || currentProject.script || "No document loaded yet.";

        // Show typing indicator
        const typingId = appendChatBubble("bot", "<i>Thinking...</i>");

        try {
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ message: msg, context: context })
            });
            const data = await response.json();
            
            // Remove typing bubble
            const typingBubble = document.getElementById(typingId);
            if (typingBubble) typingBubble.remove();

            if (response.ok) {
                appendChatBubble("bot", data.response);
            } else {
                appendChatBubble("bot", `Sorry, I ran into an error: ${data.error}`);
            }
        } catch (err) {
            const typingBubble = document.getElementById(typingId);
            if (typingBubble) typingBubble.remove();
            appendChatBubble("bot", "Sorry, failed to communicate with the AI model.");
        }
    }

    chatSend.addEventListener("click", sendChatMessage);
    chatInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            sendChatMessage();
        }
    });

    function appendChatBubble(sender, text) {
        const bubble = document.createElement("div");
        const bubbleId = "chat-bubble-" + uuidv4_fallback();
        bubble.id = bubbleId;
        bubble.className = `message-bubble ${sender}`;
        bubble.innerHTML = text;
        chatMessages.appendChild(bubble);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return bubbleId;
    }
}

// Simple fallback UUID generator for unique bubble IDs
function uuidv4_fallback() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        var r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}

// ==========================================
// COMMON HELPERS
// ==========================================
function showLoadingOverlay(message) {
    // We reuse the compilation logger on Screen 4 for general loading overlays
    navigateToStep(4);
    document.getElementById("compilationResults").style.display = "none";
    document.getElementById("compilationLogger").style.display = "block";
    document.getElementById("progressStatus").textContent = message;
    
    // Clear list, print basic load text
    const container = document.getElementById("logContainer");
    container.innerHTML = `<div class="log-entry active"><span class="log-icon-active"></span> Running pipeline step...</div>`;
}

function hideLoadingOverlay() {
    // Just a clean transition reset helper
}

function resetToStart() {
    currentProject = {
        id: null,
        filename: "",
        text: "",
        analysis: {},
        script: "",
        storyboard: [],
        audio: "",
        video: ""
    };
    selectedFile = null;
    document.getElementById("fileInput").value = "";
    document.getElementById("selectedFileInfo").style.display = "none";
    document.getElementById("avatarFileInput").value = "";
    
    navigateToStep(1);
}

// ==========================================
// INTERACTIVE LIVE VOICE ASSISTANT (SPEECH-TO-TEXT & TEXT-TO-SPEECH)
// ==========================================
function setupVoiceAssistantListeners() {
    const btnVoiceMic = document.getElementById("btnVoiceMic");
    const voiceStatus = document.getElementById("voiceAssistantStatus");
    const voiceStatusDot = document.getElementById("voiceAssistantStatusDot");
    const voiceQueryDisplay = document.getElementById("voiceQueryDisplay");
    const outputVideo = document.getElementById("outputVideo");

    let recognition = null;
    let isListening = false;
    let synth = window.speechSynthesis;
    let speechUtterance = null;

    // Check if Web Speech API is supported
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        voiceQueryDisplay.textContent = "Voice Assistant is not supported in this browser. Please use Google Chrome or Edge.";
        btnVoiceMic.disabled = true;
        return;
    }

    recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    // Event Handler: Start Voice Recording
    btnVoiceMic.addEventListener("click", () => {
        // If speaking, stop it
        if (synth.speaking) {
            synth.cancel();
            resetVoiceStatus();
            return;
        }

        if (isListening) {
            recognition.stop();
            return;
        }

        // Pause explainer video immediately when asking doubt
        if (!outputVideo.paused) {
            outputVideo.pause();
        }

        startListening();
    });

    function startListening() {
        try {
            isListening = true;
            btnVoiceMic.style.backgroundColor = "rgba(239, 68, 68, 0.25)"; // red background
            btnVoiceMic.style.borderColor = "#ef4444"; // red border
            btnVoiceMic.innerHTML = "🛑";
            voiceStatus.textContent = "Listening to your voice...";
            voiceStatusDot.style.backgroundColor = "#ef4444"; // red dot
            voiceStatusDot.style.boxShadow = "0 0 10px #ef4444";
            voiceQueryDisplay.textContent = "Speak clearly. Click the red button to finish speaking.";

            recognition.start();
        } catch (err) {
            console.error("Speech recognition start failed:", err);
            resetVoiceStatus();
        }
    }

    recognition.onresult = async (event) => {
        const queryText = event.results[0][0].transcript;
        console.log("Transcribed doubt:", queryText);

        voiceQueryDisplay.innerHTML = `<strong>You asked:</strong> "${queryText}"`;
        voiceStatus.textContent = "Thinking...";
        voiceStatusDot.style.backgroundColor = "#f59e0b"; // amber dot
        voiceStatusDot.style.boxShadow = "0 0 10px #f59e0b";
        btnVoiceMic.innerHTML = "⏳";
        btnVoiceMic.style.backgroundColor = "rgba(245, 158, 11, 0.25)";
        btnVoiceMic.style.borderColor = "#f59e0b";

        // Determine context (use current project extracted text or script)
        const context = currentProject.text || currentProject.script || "No context loaded yet.";
        const currentTimestamp = outputVideo.currentTime ? `[At video timestamp: ${Math.floor(outputVideo.currentTime)} seconds]` : "";
        const messageToSend = `${currentTimestamp} User asked voice question: ${queryText}`;

        try {
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ message: messageToSend, context: context })
            });
            const data = await response.json();

            if (response.ok) {
                const answer = data.response;
                voiceQueryDisplay.innerHTML = `<strong>You:</strong> "${queryText}"<br><br><strong>AI Answer:</strong> ${answer}`;
                speakResponse(answer);
            } else {
                voiceQueryDisplay.textContent = "Sorry, the AI could not process your doubt.";
                resetVoiceStatus();
            }
        } catch (err) {
            voiceQueryDisplay.textContent = "Network error. Failed to get doubt explanation.";
            resetVoiceStatus();
        }
    };

    recognition.onerror = (event) => {
        console.error("Speech recognition error:", event.error);
        if (event.error === "no-speech") {
            voiceQueryDisplay.textContent = "No voice detected. Click the mic to try again.";
        } else if (event.error === "not-allowed") {
            voiceQueryDisplay.textContent = "Microphone access is blocked. Please check browser permissions.";
        } else {
            voiceQueryDisplay.textContent = `Error detecting speech: ${event.error}`;
        }
        resetVoiceStatus();
    };

    recognition.onend = () => {
        isListening = false;
        // If we are not currently thinking or speaking, reset the button UI
        if (voiceStatus.textContent === "Listening to your voice...") {
            resetVoiceStatus();
        }
    };

    function speakResponse(text) {
        // Clean markdown syntax or bold stars from response text to speak it clean
        const cleanText = text.replace(/\*/g, "").replace(/#/g, "").replace(/-/g, " ").trim();

        speechUtterance = new SpeechSynthesisUtterance(cleanText);
        
        // Find a clear English natural voice if available
        const voices = synth.getVoices();
        const enVoice = voices.find(v => v.lang.includes("en-US") || v.lang.includes("en-GB"));
        if (enVoice) {
            speechUtterance.voice = enVoice;
        }

        speechUtterance.onstart = () => {
            voiceStatus.textContent = "AI speaking response...";
            voiceStatusDot.style.backgroundColor = "#3b82f6"; // blue dot
            voiceStatusDot.style.boxShadow = "0 0 10px #3b82f6";
            btnVoiceMic.innerHTML = "🔊";
            btnVoiceMic.style.backgroundColor = "rgba(59, 130, 246, 0.25)";
            btnVoiceMic.style.borderColor = "#3b82f6";
        };

        speechUtterance.onend = () => {
            voiceStatus.textContent = "AI Live Assistant Ready";
            voiceStatusDot.style.backgroundColor = "#22c55e"; // green dot
            voiceStatusDot.style.boxShadow = "none";
            btnVoiceMic.innerHTML = "🎙️";
            btnVoiceMic.style.backgroundColor = "rgba(99, 102, 241, 0.15)";
            btnVoiceMic.style.borderColor = "var(--color-accent)";
            voiceQueryDisplay.innerHTML += "<br><br><span style='color: var(--color-success); font-weight: 500;'>Doubt solved! Press play to resume the video.</span>";
        };

        speechUtterance.onerror = (e) => {
            console.error("Speech synthesis error:", e);
            resetVoiceStatus();
        };

        synth.speak(speechUtterance);
    }

    function resetVoiceStatus() {
        isListening = false;
        voiceStatus.textContent = "AI Live Assistant Ready";
        voiceStatusDot.style.backgroundColor = "#22c55e"; // green dot
        voiceStatusDot.style.boxShadow = "none";
        btnVoiceMic.innerHTML = "🎙️";
        btnVoiceMic.style.backgroundColor = "rgba(99, 102, 241, 0.15)";
        btnVoiceMic.style.borderColor = "var(--color-accent)";
    }
}