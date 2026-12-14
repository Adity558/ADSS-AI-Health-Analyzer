/**
 * ============================================================================
 * EXPORT MODULE - PDF & DOCX GENERATION
 * ============================================================================
 */

async function downloadPDF() {
    const pdfBtn = document.getElementById("downloadPdfBtn");
    if (!pdfBtn) return;

    const originalText = pdfBtn.innerHTML;

    try {
        pdfBtn.disabled = true;
        pdfBtn.innerHTML = `
            <span class="btn-spinner" style="width:14px; height:14px; border-width:2px;"></span>
            Generating PDF...
        `;

        const reportData = window.currentReport || window.originalReport;
        const currentLang = window.currentLanguage || "English";
        const fileName = window.reportFilename || "medical_report.pdf";

        const response = await fetch("/reports/download/pdf", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                report: reportData,
                language: currentLang,
                filename: fileName
            })
        });

        if (!response.ok) {
            const errJson = await response.json().catch(() => ({}));
            throw new Error(errJson.error || "Failed to generate PDF document.");
        }

        const blob = await response.blob();
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = downloadUrl;
        a.download = currentLang.toLowerCase() === "hindi" ? "medical_report_hindi.pdf" : "medical_report_english.pdf";
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(downloadUrl);

    } catch (error) {
        console.error("PDF Download Error:", error);
        alert("Error downloading PDF: " + error.message);
    } finally {
        pdfBtn.disabled = false;
        pdfBtn.innerHTML = originalText;
    }
}

async function downloadDOCX() {
    const docxBtn = document.getElementById("downloadDocxBtn");
    if (!docxBtn) return;

    const originalText = docxBtn.innerHTML;

    try {
        docxBtn.disabled = true;
        docxBtn.innerHTML = `
            <span class="btn-spinner" style="width:14px; height:14px; border-width:2px;"></span>
            Generating DOCX...
        `;

        const reportData = window.currentReport || window.originalReport;
        const currentLang = window.currentLanguage || "English";

        const response = await fetch("/reports/download/docx", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                report: reportData,
                language: currentLang
            })
        });

        if (!response.ok) {
            const errJson = await response.json().catch(() => ({}));
            throw new Error(errJson.error || "Failed to generate DOCX document.");
        }

        const blob = await response.blob();
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = downloadUrl;
        a.download = currentLang.toLowerCase() === "hindi" ? "medical_report_hindi.docx" : "medical_report_english.docx";
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(downloadUrl);

    } catch (error) {
        console.error("DOCX Download Error:", error);
        alert("Error downloading DOCX: " + error.message);
    } finally {
        docxBtn.disabled = false;
        docxBtn.innerHTML = originalText;
    }
}

/**
 * Native Browser Print / Save as PDF
 */
function printReport() {
    window.print();
}

