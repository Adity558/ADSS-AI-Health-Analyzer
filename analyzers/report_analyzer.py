from schemas.report_schema import MedicalReportAnalysis
from config.analyzer_config import ANALYZER_CONFIG
from analyzers.symptom_extractor import extract_symptom
from analyzers.adss_extractor import extract_adss
from analyzers.findings_extractor import extract_findings
from analyzers.advice_extractor import extract_advice
from analyzers.followup_extractor import extract_follow_up
from analyzers.other_issues_extractor import extract_other_issues

def analyze_medical_report(text: str) -> MedicalReportAnalysis:

    result = {
        "adss": None,
        "symptoms": [],
        "findings": [],
        "doctor_advice": [],
        "follow_up": None,
        "other_issues": [],
    }

    # adss analyzer
    if ANALYZER_CONFIG["adss"]:

        try:
            result["adss"] = extract_adss(text)

        except Exception as error:
            print(
                "ADSS Analyzer Error:",
                error
            )

    # symptom analyzer
    if ANALYZER_CONFIG["symptoms"]:

        try: 
            result["symptoms"] = extract_symptom(text)

        except Exception as error:
            print(
                "Symptom Analyzer Error:",
                error
            )

    #findings analyzer
    if ANALYZER_CONFIG["findings"]:

        try:
            result["findings"] = extract_findings(text)

        except Exception as error:
            print(
                "Findings Analyzer Error:",
                error
            )

    #doctor_advice analyzer
    if ANALYZER_CONFIG["doctor_advice"]:
        try:
            result["doctor_advice"] = extract_advice(text)
        
        except Exception as error:
            print(
                "Doctor_advice Analyzer Error:",
                error
            ) 

    #follow_up analyzer
    if ANALYZER_CONFIG["follow_up"]:
        try:
            result["follow_up"] = extract_follow_up(text)
        
        except Exception as error:
            print(
                "Follow_up Analyzer Error:",
                error
            ) 

    #other_issue analyzer
    if ANALYZER_CONFIG["other_issues"]:
        try:
            result["other_issues"] = extract_other_issues(text)
        
        except Exception as error:
            print(
                "Other_issues Analyzer Error:",
                error
            ) 

    return MedicalReportAnalysis(**result)