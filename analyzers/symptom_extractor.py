import re 

def extract_symptom(text: str) -> list[str]:

    symptoms = []
    
    #find the symptoms section
    pattern = (
        r"symptoms Documented"
        r"(.*?)"
        r"(?:Clinician Notes|Clinical Findings|"
        r"Recommendations|Plan Recorded|"
        r"Follow-up|Next Review|$)"
    )

    match = re.search(
        pattern,
        text,
        re.IGNORECASE |re.DOTALL
    )

    #if no symptom section is found
    if not match:
        return symptoms

    #get only the symptoms section
    symptoms_section = match.group(1)

    #split section into individual lines
    lines = symptoms_section.splitlines()

    for line in lines:

        symptom = line.strip()

        #remove bullet symbols
        symptom = symptom.lstrip(
            "•-*"
        ).strip()

        if symptom:
            symptoms.append(symptom)

    return(symptoms)