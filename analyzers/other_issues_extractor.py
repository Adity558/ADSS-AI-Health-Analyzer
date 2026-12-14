import re

def extract_other_issues(text: str) -> list[str]:

    other_issues = []
    
    #find other issues / additional notes section

    pattern = (
        r"(?:Other Issues|Additional Notes)"
        r"(.*?)"
        r"(?:Conclusion|Clinical Summary|$)"
    )

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.DOTALL
    )

    #if no other issue section is found
    if not match:
        return other_issues

    #get only the other-issue section
    issues_section = match.group(1).strip()

    #split section into individual lines
    lines = issues_section.splitlines()

    for line in lines:
        issue = line.strip()

        #remove bullet/list symbols
        issue = issue.lstrip(
            "•-* "
        ).strip()

        if issue:
            other_issues.append(issue)

    return other_issues