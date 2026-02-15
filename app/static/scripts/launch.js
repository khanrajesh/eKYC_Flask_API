(function () {
    "use strict";

    const forms = document.querySelectorAll("[data-endpoint-form]");
    const responseOutput = document.getElementById("responseOutput");
    const statusBadge = document.getElementById("statusBadge");
    const requestMeta = document.getElementById("requestMeta");
    const historyList = document.getElementById("historyList");
    const copyResponseBtn = document.getElementById("copyResponseBtn");
    const previewImage = document.getElementById("inputPreview");
    const previewHint = document.getElementById("previewHint");

    let latestSerializedResponse = "";
    const maxHistoryItems = 6;
    const historyItems = [];

    function setStatus(label, tone) {
        statusBadge.textContent = label;
        statusBadge.classList.remove("idle", "pending", "success", "error");
        statusBadge.classList.add(tone);
    }

    function formatNow() {
        return new Date().toLocaleTimeString();
    }

    function safeJsonParse(text) {
        try {
            return JSON.parse(text);
        } catch (error) {
            return { raw: text };
        }
    }

    function renderHistory() {
        historyList.innerHTML = "";
        if (historyItems.length === 0) {
            const placeholder = document.createElement("li");
            placeholder.textContent = "No requests yet.";
            historyList.appendChild(placeholder);
            return;
        }

        historyItems.forEach((item) => {
            const row = document.createElement("li");
            row.textContent = item;
            historyList.appendChild(row);
        });
    }

    function pushHistory(endpoint, statusCode, durationMs) {
        const stamp = formatNow();
        const item = `${stamp} | ${endpoint} | HTTP ${statusCode} | ${durationMs} ms`;
        historyItems.unshift(item);
        if (historyItems.length > maxHistoryItems) {
            historyItems.pop();
        }
        renderHistory();
    }

    function findPreviewSource(payload) {
        const values = Object.values(payload);
        for (const value of values) {
            if (typeof value !== "string") {
                continue;
            }
            const trimmed = value.trim();
            if (
                trimmed.startsWith("http://") ||
                trimmed.startsWith("https://") ||
                trimmed.startsWith("data:image/")
            ) {
                return trimmed;
            }
        }
        return "";
    }

    function updatePreview(payload) {
        const src = findPreviewSource(payload);
        if (!src) {
            previewImage.classList.add("hidden");
            previewHint.classList.remove("hidden");
            previewImage.removeAttribute("src");
            return;
        }

        previewImage.src = src;
        previewImage.classList.remove("hidden");
        previewHint.classList.add("hidden");
    }

    function collectPayload(form) {
        const payload = {};
        const fields = form.querySelectorAll("[name]");
        fields.forEach((field) => {
            const value = field.value.trim();
            if (value !== "") {
                payload[field.name] = value;
            }
        });
        return payload;
    }

    function setButtonBusy(form, isBusy) {
        const submitButton = form.querySelector("button[type='submit']");
        if (!submitButton) {
            return;
        }
        submitButton.disabled = isBusy;
        if (isBusy) {
            submitButton.dataset.originalLabel = submitButton.textContent;
            submitButton.textContent = "Running...";
        } else if (submitButton.dataset.originalLabel) {
            submitButton.textContent = submitButton.dataset.originalLabel;
            submitButton.removeAttribute("data-original-label");
        }
    }

    async function submitForm(event) {
        event.preventDefault();
        const form = event.currentTarget;
        const endpoint = form.dataset.endpoint;
        const payload = collectPayload(form);

        if (Object.keys(payload).length === 0) {
            setStatus("Input required", "error");
            requestMeta.textContent = "Enter request fields before submitting.";
            responseOutput.textContent = JSON.stringify(
                { error: "Payload is empty. Fill at least one field." },
                null,
                2
            );
            return;
        }

        updatePreview(payload);
        setButtonBusy(form, true);
        setStatus("Processing", "pending");
        requestMeta.textContent = `Calling ${endpoint}...`;

        const start = performance.now();
        try {
            const response = await fetch(endpoint, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });

            const rawText = await response.text();
            const parsed = safeJsonParse(rawText);
            const duration = Math.round(performance.now() - start);
            const serialized = JSON.stringify(parsed, null, 2);

            latestSerializedResponse = serialized;
            responseOutput.textContent = serialized;
            pushHistory(endpoint, response.status, duration);

            const tone = response.ok ? "success" : "error";
            const label = response.ok ? "Success" : "Error";
            setStatus(label, tone);
            requestMeta.textContent = `${endpoint} | HTTP ${response.status} | ${duration} ms`;
        } catch (error) {
            const duration = Math.round(performance.now() - start);
            const serialized = JSON.stringify(
                {
                    error: "Request failed",
                    devMsg: String(error)
                },
                null,
                2
            );

            latestSerializedResponse = serialized;
            responseOutput.textContent = serialized;
            pushHistory(endpoint, "network", duration);
            setStatus("Network Error", "error");
            requestMeta.textContent = `${endpoint} | request failed after ${duration} ms`;
        } finally {
            setButtonBusy(form, false);
        }
    }

    async function copyResponse() {
        if (!latestSerializedResponse) {
            return;
        }

        try {
            await navigator.clipboard.writeText(latestSerializedResponse);
            copyResponseBtn.textContent = "Copied";
            setTimeout(() => {
                copyResponseBtn.textContent = "Copy";
            }, 1000);
        } catch (error) {
            copyResponseBtn.textContent = "Failed";
            setTimeout(() => {
                copyResponseBtn.textContent = "Copy";
            }, 1000);
        }
    }

    forms.forEach((form) => {
        form.addEventListener("submit", submitForm);
    });

    copyResponseBtn.addEventListener("click", copyResponse);
    renderHistory();
})();
