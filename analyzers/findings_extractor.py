import re 

def extract_findings(text: str) -> list[str]:

    findings = []

    #find the clinical findings / clinician notes section

    pattern = (
        r"(?:Clinical Findings|Clinician Notes)"
        r"(.*?)"
        r"(?:Recommendations|Plan Recorded|"
        r"Doctor Advice|Follow-up|Next Review|$)"
    )

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.DOTALL
    )

    #if no findings section is found
    if not match:
        return findings

    #get only the findings section
    findings_section = match.group(1)

    #split into individual lines
    lines = findings_section.splitlines()

    for line in lines:
        finding = line.strip()

        #remove bullet/list symbols
        finding = finding.lstrip(
            
            "•-* "
        ).strip()

        if finding:
            findings.append(finding)

    return findings