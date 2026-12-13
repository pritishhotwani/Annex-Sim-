
const pages = {
    dashboard: "Overview",
    face: "Face Studio",
    voice: "Voice Studio",
    about: "About MIRROR AI"
};

function showPage(pageName) {
    if (!pages[pageName]) return;

    document.querySelectorAll(".page").forEach(page => {
        page.classList.add("hidden");
    });

    document.getElementById(pageName).classList.remove("hidden");

    document.querySelectorAll(".nav-item").forEach(button => {
        button.classList.toggle(
            "active",
            button.dataset.page === pageName
        );
    });

    document.getElementById("page-heading").textContent =
        pages[pageName];

    document.getElementById("current-section").textContent =
        pageName.toUpperCase();
}


document.querySelectorAll("[data-page]").forEach(button => {
    button.addEventListener("click", () => {
        showPage(button.dataset.page);
    });
});

document.querySelectorAll("[data-open]").forEach(button => {
    button.addEventListener("click", () => {
        showPage(button.dataset.open);
    });
});


// FACE STUDIO


async function processImage() {
    const file = document.getElementById("image-input").files[0];
    const consent = document.getElementById("image-consent").checked;
    const status = document.getElementById("face-status");
    const preview = document.getElementById("image-preview");
    const button = document.getElementById("process-image");

    if (!file) {
        status.textContent = "Please select an image first.";
        return;
    }

    if (!consent) {
        status.textContent = "Image permission is required.";
        return;
    }

    const formData = new FormData();
    formData.append("image", file);
    formData.append("consent", "true");

    button.disabled = true;
    button.textContent = "Processing...";

    status.textContent = "Processing your portrait...";
    preview.textContent = "Please wait...";

    try {
        const response = await fetch("/api/face-studio", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Processing failed.");
        }

        // Create image preview
        const image = document.createElement("img");

        image.src = result.image_url + "?t=" + Date.now();
        image.alt = "AI edited portrait";

        const label = document.createElement("p");
        label.textContent = result.label || "AI-EDITED IMAGE";
        label.className = "ai-label";

        preview.replaceChildren(image, label);

        status.textContent = "Portrait processed successfully!";

    } catch (error) {
        preview.textContent = "Unable to display processed image.";
        status.textContent = error.message;

    } finally {
        button.disabled = false;
        button.textContent = "Process Portrait →";
    }
}

document.getElementById("process-image")
    .addEventListener("click", processImage);

// VOICE STUDIO

const voiceSelect = document.getElementById("voice-select");

function loadVoices() {
    const voices = window.speechSynthesis.getVoices();

    voiceSelect.replaceChildren();

    voices.forEach((voice, index) => {
        const option = document.createElement("option");

        option.value = index;
        option.textContent = `${voice.name} (${voice.lang})`;

        voiceSelect.appendChild(option);
    });
}

if ("speechSynthesis" in window) {
    window.speechSynthesis.onvoiceschanged = loadVoices;
    loadVoices();
}

document.getElementById("generate-voice")
    .addEventListener("click", () => {

        const text = document.getElementById("voice-text").value.trim();

        if (!text) {
            alert("Enter some text first.");
            return;
        }

        if (!("speechSynthesis" in window)) {
            alert("Speech synthesis is not supported by this browser.");
            return;
        }

        const voices = speechSynthesis.getVoices();
        const selectedIndex = Number(voiceSelect.value);

        if (!voices.length || !voices[selectedIndex]) {
            alert("No available voice found.");
            return;
        }

        speechSynthesis.cancel();

        const speech = new SpeechSynthesisUtterance(text);

        speech.voice = voices[selectedIndex];
        speech.rate = 1;
        speech.pitch = 1;

        speechSynthesis.speak(speech);
    });


document.getElementById("stop-voice")
    .addEventListener("click", () => {
        if ("speechSynthesis" in window) {
            speechSynthesis.cancel();
        }
    });
