document.addEventListener("DOMContentLoaded", () => {
    const statusIndicator = document.getElementById("status-indicator");
    const statusText = statusIndicator.querySelector(".text");
    const generateBtn = document.getElementById("generate-btn");
    const btnText = generateBtn.querySelector(".btn-text");
    const loader = generateBtn.querySelector(".loader");
    const logWindow = document.getElementById("log-output");

    // Ping Backend to check Resolve connection
    async function checkStatus() {
        try {
            const res = await fetch("/api/status");
            const data = await res.json();
            
            if (data.status === "connected") {
                statusIndicator.className = "status-connected";
                statusText.textContent = "Timeline: " + data.timeline;
            } else {
                statusIndicator.className = "status-disconnected";
                statusText.textContent = "Resolve Not Found";
            }
        } catch (err) {
            statusIndicator.className = "status-disconnected";
            statusText.textContent = "Offline";
        }
    }

    function log(message) {
        logWindow.classList.remove("hidden");
        const p = document.createElement("div");
        p.textContent = `> ${message}`;
        logWindow.appendChild(p);
        logWindow.scrollTop = logWindow.scrollHeight;
    }

    generateBtn.addEventListener("click", async () => {
        btnText.classList.add("hidden");
        loader.classList.remove("hidden");
        generateBtn.classList.add("loading");
        logWindow.innerHTML = ""; // Clear logs
        
        log("Initiating generation sequence...");

        try {
            const res = await fetch("/api/generate", {
                method: "POST"
            });
            const data = await res.json();
            
            if (res.ok) {
                log(data.message);
                log("Process completed via API injection.");
            } else {
                log("Error: " + data.error);
            }
        } catch (err) {
            log("Critical Error: Unable to reach backend server.");
        } finally {
            btnText.classList.remove("hidden");
            loader.classList.add("hidden");
            generateBtn.classList.remove("loading");
        }
    });

    // Check status on load and poll every 5s
    checkStatus();
    setInterval(checkStatus, 5000);
});
