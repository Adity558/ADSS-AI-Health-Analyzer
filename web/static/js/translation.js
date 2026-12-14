/**
 * ============================================================================
 * TRANSLATION MODULE - ENGLISH <-> HINDI DEVANAGARI
 * ============================================================================
 */

async function translateToHindi() {
    const hindiBtn = document.getElementById("translateHindiBtn");
    const englishBtn = document.getElementById("englishBtn");

    if (window.hindiReport) {
        // Use cached translation
        window.currentReport = window.hindiReport;
        window.currentLanguage = "Hindi";
        
        if (hindiBtn) hindiBtn.style.display = "none";
        if (englishBtn) englishBtn.style.display = "inline-flex";

        if (typeof renderReport === "function") {
            renderReport(window.currentReport);
        }
        return;
    }

    const originalHtml = hindiBtn ? hindiBtn.innerHTML : "";

    try {
        if (hindiBtn) {
            hindiBtn.disabled = true;
            hindiBtn.innerHTML = `
                <span class="btn-spinner" style="width:14px; height:14px; border-width:2px;"></span>
                Translating to Hindi...
            `;
        }

        const response = await fetch("/reports/translate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(window.originalReport)
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "Translation request failed.");
        }

        window.hindiReport = data.report;
        window.currentReport = window.hindiReport;
        window.currentLanguage = "Hindi";

        if (hindiBtn) hindiBtn.style.display = "none";
        if (englishBtn) englishBtn.style.display = "inline-flex";

        if (typeof renderReport === "function") {
            renderReport(window.currentReport);
        }

    } catch (error) {
        console.error("Translation Error:", error);
        alert("Failed to translate report: " + error.message);
    } finally {
        if (hindiBtn) {
            hindiBtn.disabled = false;
            hindiBtn.innerHTML = originalHtml;
        }
    }
}

function showEnglish() {
    const hindiBtn = document.getElementById("translateHindiBtn");
    const englishBtn = document.getElementById("englishBtn");

    window.currentReport = window.originalReport;
    window.currentLanguage = "English";

    if (englishBtn) englishBtn.style.display = "none";
    if (hindiBtn) hindiBtn.style.display = "inline-flex";

    if (typeof renderReport === "function") {
        renderReport(window.currentReport);
    }
}
