/**
 * ============================================================================
 * MAIN APPLICATION MODULE - UPLOADER & REPORT RENDERER
 * ============================================================================
 */

document.addEventListener("DOMContentLoaded", () => {
    // ------------------------------------------------------------------------
    // DASHBOARD UPLOAD HANDLERS
    // ------------------------------------------------------------------------
    const fileInput = document.getElementById("medicalFile");
    const dropZone = document.getElementById("dropArea");
    const selectedFilePreview = document.getElementById("selectedFile");
    const fileNameSpan = document.getElementById("fileName");
    const fileSizeSpan = document.getElementById("fileSize");
    const removeFileBtn = document.getElementById("removeFileBtn");
    const uploadForm = document.getElementById("uploadForm");
    const analyzeButton = document.getElementById("analyzeButton");

    if (dropZone && fileInput) {
        // Drag over & leave effects
        dropZone.addEventListener("dragover", (e) => {
            e.preventDefault();
            dropZone.classList.add("dragover");
        });

        dropZone.addEventListener("dragleave", () => {
            dropZone.classList.remove("dragover");
        });

        // Drop event
        dropZone.addEventListener("drop", (e) => {
            e.preventDefault();
            dropZone.classList.remove("dragover");
            if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
                fileInput.files = e.dataTransfer.files;
                handleFileSelection(e.dataTransfer.files[0]);
            }
        });

        // File input change
        fileInput.addEventListener("change", () => {
            if (fileInput.files.length > 0) {
                handleFileSelection(fileInput.files[0]);
            }
        });
    }

    if (removeFileBtn && fileInput) {
        removeFileBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            fileInput.value = "";
            if (selectedFilePreview) selectedFilePreview.style.display = "none";
            if (analyzeButton) analyzeButton.disabled = true;
        });
    }

    if (uploadForm) {
        uploadForm.addEventListener("submit", (e) => {
            if (!fileInput || !fileInput.files.length) {
                alert("Please select a medical PDF report before analyzing.");
                e.preventDefault();
                return;
            }

            if (analyzeButton) {
                analyzeButton.disabled = true;
                analyzeButton.innerHTML = `
                    <span class="btn-spinner"></span>
                    Analyzing Medical Report...
                `;
            }
        });
    }

    function handleFileSelection(file) {
        if (!file) return;

        const isPdf = file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf");
        if (!isPdf) {
            alert("Only PDF files are supported. Please select a valid medical PDF.");
            fileInput.value = "";
            if (selectedFilePreview) selectedFilePreview.style.display = "none";
            if (analyzeButton) analyzeButton.disabled = true;
            return;
        }

        if (fileNameSpan) fileNameSpan.textContent = file.name;
        if (fileSizeSpan) fileSizeSpan.textContent = formatBytes(file.size);
        if (selectedFilePreview) selectedFilePreview.style.display = "flex";
        if (analyzeButton) analyzeButton.disabled = false;
    }

    function formatBytes(bytes) {
        if (bytes === 0) return "0 Bytes";
        const k = 1024;
        const sizes = ["Bytes", "KB", "MB", "GB"];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
    }

    // ------------------------------------------------------------------------
    // REPORT RESULT INITIALIZATION
    // ------------------------------------------------------------------------
    if (window.originalReport && Object.keys(window.originalReport).length > 0) {
        window.currentReport = window.originalReport;
        window.currentLanguage = window.originalReport.language || (window.originalReport.status === "सफल" ? "Hindi" : "English");
        renderReport(window.currentReport);
    } else {
        const savedReport = sessionStorage.getItem("pasted_report");
        if (savedReport) {
            try {
                const parsed = JSON.parse(savedReport);
                window.originalReport = parsed;
                window.currentReport = parsed;
                window.currentLanguage = parsed.language || (parsed.status === "सफल" ? "Hindi" : "English");
                renderReport(window.currentReport);
            } catch (e) {
                console.warn("Failed to parse sessionStorage report:", e);
            }
        }
    }
});

/**
 * Main Report Rendering Function
 */
function renderReport(report) {
    const reportContentContainer = document.getElementById("reportContent");
    const evidenceContainer = document.getElementById("evidenceContainer");
    const evidenceCountBadge = document.getElementById("evidenceCount");

    if (!report) return;

    // Helper functions
    const safeStr = (val) => (val === null || val === undefined) ? "" : String(val);
    const escapeHtml = (val) => safeStr(val)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");

    const toArray = (val) => Array.isArray(val) ? val : (val ? [val] : []);

    const renderListHTML = (items) => {
        const arr = toArray(items);
        if (!arr.length) return `<p style="color:var(--slate-400); font-style:italic;">No records found.</p>`;
        return `<ul class="custom-list">${arr.map(i => `<li>${escapeHtml(i)}</li>`).join("")}</ul>`;
    };

    // Extract Sections
    const analysis = report.analysis || (report.report ? report.report.analysis : {}) || {};
    const aiAnalysis = report.ai_analysis || (report.report ? report.report.ai_analysis : {}) || {};
    const retrieval = report.medical_retrieval || (report.report ? report.report.medical_retrieval : {}) || {};
    const synthesis = report.evidence_synthesis || (report.report ? report.report.evidence_synthesis : {}) || {};

    let html = "";

    // 1. Executive Summary Block
    if (aiAnalysis.summary) {
        html += `
            <div class="section-block" style="background: linear-gradient(135deg, var(--primary-light) 0%, #f0f7ff 100%); border-color: var(--primary-border);">
                <div class="section-block-title" style="color: var(--primary);">
                    ⚡ Executive AI Summary
                </div>
                <p style="font-size: 15px; color: var(--slate-700); leading: 1.7;">
                    ${escapeHtml(aiAnalysis.summary)}
                </p>
            </div>
        `;
    }

    // 2. ADSS Assessment Scores
    if (analysis.adss) {
        const adss = analysis.adss;
        const items = [
            { key: "anxiety", label: "Anxiety Score (चिंता)" },
            { key: "depression", label: "Depression Score (अवसाद)" },
            { key: "stress", label: "Stress Score (तनाव)" }
        ];

        let cardsHtml = "";
        items.forEach(item => {
            const data = adss[item.key];
            if (data) {
                let score = typeof data === "object" ? (data.score ?? data.value ?? "") : data;
                let severity = typeof data === "object" ? (data.severity ?? "") : "";
                let source = typeof data === "object" ? (data.source ?? "") : "";

                let sevLower = severity.toLowerCase();
                let badgeClass = "severity-normal";
                if (sevLower.includes("severe") || sevLower.includes("गंभीर") || sevLower.includes("उच्च")) {
                    badgeClass = "severity-severe";
                } else if (sevLower.includes("moderate") || sevLower.includes("मध्यम")) {
                    badgeClass = "severity-moderate";
                }

                cardsHtml += `
                    <div class="score-card">
                        <div class="score-card-title">${item.label}</div>
                        <div class="score-card-number">${escapeHtml(score)}</div>
                        ${severity ? `<span class="score-badge ${badgeClass}">${escapeHtml(severity)}</span>` : ""}
                        ${source ? `<div style="font-size: 11px; color: var(--slate-500); margin-top: 6px;">📍 ${escapeHtml(source)}</div>` : ""}
                    </div>
                `;
            }
        });

        if (cardsHtml) {
            html += `
                <div class="section-block">
                    <div class="section-block-title">📊 ADSS Assessment (Anxiety, Depression, Stress Scale)</div>
                    <div class="score-cards-grid">${cardsHtml}</div>
                </div>
            `;
        }
    }

    // 3. Clinical Symptoms & Findings Grid
    html += `
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 20px; margin-bottom: 24px;">
            <div class="section-block" style="margin-bottom: 0;">
                <div class="section-block-title">🩺 Symptoms Reported (लक्षण)</div>
                ${renderListHTML(analysis.symptoms)}
            </div>
            <div class="section-block" style="margin-bottom: 0;">
                <div class="section-block-title">🔍 Clinical Findings (नैदानिक निष्कर्ष)</div>
                ${renderListHTML(analysis.findings)}
            </div>
        </div>
    `;

    // 4. Other Issues if present
    if (analysis.other_issues && analysis.other_issues.length) {
        html += `
            <div class="section-block">
                <div class="section-block-title">⚠️ Additional Reported Concerns (अन्य समस्याएं)</div>
                ${renderListHTML(analysis.other_issues)}
            </div>
        `;
    }

    // 5. Doctor Advice & Follow Up
    html += `
        <div class="section-block">
            <div class="section-block-title">👨‍⚕️ Doctor's Advice & Recommendations (चिकित्सक सलाह)</div>
            ${renderListHTML(analysis.doctor_advice)}
            ${analysis.follow_up ? `
                <div style="margin-top: 16px; padding: 12px 16px; background: white; border-radius: var(--radius-sm); border: 1px solid var(--slate-200);">
                    <strong style="color: var(--primary);">Follow-up Timeline (समीक्षा की समय सीमा):</strong> ${escapeHtml(analysis.follow_up)}
                </div>
            ` : ""}
        </div>
    `;

    // 6. AI Observations & Follow-up Points
    if (aiAnalysis.observations && aiAnalysis.observations.length) {
        html += `
            <div class="section-block">
                <div class="section-block-title">💡 Detailed AI Observations (एआई अवलोकन)</div>
                ${renderListHTML(aiAnalysis.observations)}
            </div>
        `;
    }

    if (aiAnalysis.follow_up_points && aiAnalysis.follow_up_points.length) {
        html += `
            <div class="section-block">
                <div class="section-block-title">🎯 AI Key Action Points (कार्रवाई के मुख्य बिंदु)</div>
                ${renderListHTML(aiAnalysis.follow_up_points)}
            </div>
        `;
    }

    // 7. Relevant Topics (Tags)
    if (aiAnalysis.relevant_topics && aiAnalysis.relevant_topics.length) {
        html += `
            <div class="section-block">
                <div class="section-block-title">🏷️ Relevant Medical Topics (प्रासंगिक विषय)</div>
                <div class="tags-wrapper">
                    ${aiAnalysis.relevant_topics.map(t => `<span class="topic-tag"># ${escapeHtml(t)}</span>`).join("")}
                </div>
            </div>
        `;
    }

    // 8. Safety Flags if any
    if (aiAnalysis.safety_flags && aiAnalysis.safety_flags.length) {
        html += `
            <div class="alert-box error" style="margin-top: 20px;">
                <div style="font-weight: 700; font-size: 15px;">⚠️ Safety Alerts Identified:</div>
                ${renderListHTML(aiAnalysis.safety_flags)}
            </div>
        `;
    }

    if (reportContentContainer) {
        reportContentContainer.innerHTML = html;
    }

    // ------------------------------------------------------------------------
    // RENDER MEDICAL EVIDENCE & LITERATURE SYNTHESIS
    // ------------------------------------------------------------------------
    if (evidenceContainer) {
        let evidenceHtml = "";
        let count = 0;

        const synthResults = toArray(synthesis.results);
        const retResults = toArray(retrieval.results);

        if (synthResults.length > 0) {
            count = synthResults.length;
            synthResults.forEach((item, index) => {
                let relClean = safeStr(item.relationship).trim();
                let relClass = relClean ? relClean.toLowerCase() : "";

                evidenceHtml += `
                    <div class="evidence-card">
                        <div class="evidence-topic-title" style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                            <div>
                                <span>📌 Topic: ${escapeHtml(item.topic || `Evidence ${index + 1}`)}</span>
                                ${item.study_type ? `<span class="study-type-tag" style="margin-left:8px;">${escapeHtml(item.study_type)}</span>` : ""}
                            </div>
                            ${relClean ? `<span class="badge-relationship rel-${escapeHtml(relClass)}">${escapeHtml(relClean)}</span>` : ""}
                        </div>
                        ${item.article_title ? `<div class="evidence-article-title" style="margin-top:10px;">${escapeHtml(item.article_title)}</div>` : ""}
                        
                        ${item.report_context ? `
                            <div class="evidence-detail-box">
                                <strong style="color: var(--slate-900);">Patient Context:</strong> ${escapeHtml(item.report_context)}
                            </div>
                        ` : ""}

                        ${item.evidence_interpretation ? `
                            <div class="evidence-detail-box" style="background-color: var(--primary-light); border: 1px solid var(--primary-border);">
                                <strong style="color: var(--primary);">Literature Evidence:</strong> ${escapeHtml(item.evidence_interpretation)}
                            </div>
                        ` : ""}

                        ${item.article_url ? `
                            <a href="${escapeHtml(item.article_url)}" target="_blank" rel="noopener noreferrer" class="evidence-link">
                                🔗 Read Full Paper on PubMed &rarr;
                            </a>
                        ` : ""}
                    </div>
                `;
            });
        } else if (retResults.length > 0) {
            count = retResults.length;
            retResults.forEach((item, index) => {
                const ev = item.evidence || {};
                evidenceHtml += `
                    <div class="evidence-card">
                        <div class="evidence-topic-title">
                            <span>📌 Topic: ${escapeHtml(item.topic || `Literature ${index + 1}`)}</span>
                            ${ev.study_type ? `<span class="study-type-tag">${escapeHtml(ev.study_type)}</span>` : ""}
                        </div>
                        ${ev.title ? `<div class="evidence-article-title">${escapeHtml(ev.title)}</div>` : ""}
                        ${ev.summary ? `<p style="font-size: 14px; color: var(--slate-600); margin-top: 8px;">${escapeHtml(ev.summary)}</p>` : ""}
                        
                        ${ev.key_findings && ev.key_findings.length ? `
                            <div class="evidence-detail-box">
                                <strong style="color: var(--slate-900);">Key Findings:</strong>
                                ${renderListHTML(ev.key_findings)}
                            </div>
                        ` : ""}

                        ${ev.url ? `
                            <a href="${escapeHtml(ev.url)}" target="_blank" rel="noopener noreferrer" class="evidence-link">
                                🔗 Read Full Paper on PubMed &rarr;
                            </a>
                        ` : ""}
                    </div>
                `;
            });
        } else {
            evidenceHtml = `<p style="color:var(--slate-400); font-style:italic;">No external medical evidence cited.</p>`;
        }

        evidenceContainer.innerHTML = evidenceHtml;
        if (evidenceCountBadge) {
            evidenceCountBadge.textContent = `${count} Studies Found`;
        }
    }
}

/**
 * RAW JSON MODAL & PASTE HANDLERS
 */
function openJsonModal() {
    const modal = document.getElementById("jsonModal");
    if (modal) modal.classList.add("active");
}

function closeJsonModal() {
    const modal = document.getElementById("jsonModal");
    if (modal) modal.classList.remove("active");
}

function submitRawJson() {
    const textarea = document.getElementById("rawJsonInput");
    if (!textarea || !textarea.value.trim()) {
        alert("Please paste valid JSON payload.");
        return;
    }

    try {
        const parsed = JSON.parse(textarea.value.trim());
        sessionStorage.setItem("pasted_report", JSON.stringify(parsed));

        window.originalReport = parsed;
        window.currentReport = parsed;
        window.currentLanguage = parsed.language || (typeof parsed.status === "string" && parsed.status === "सफल" ? "Hindi" : "English");

        closeJsonModal();

        const reportContentContainer = document.getElementById("reportContent");
        if (reportContentContainer) {
            renderReport(window.currentReport);
            const resultContainer = document.querySelector(".result-container");
            if (resultContainer) {
                resultContainer.scrollIntoView({ behavior: "smooth" });
            }
        } else {
            // On dashboard page: load result view or redirect
            window.location.href = "/reports/analyze";
        }
    } catch (err) {
        alert("Invalid JSON format: " + err.message);
    }
}