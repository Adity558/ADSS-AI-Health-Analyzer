import re

def extract_follow_up(text: str) -> str | None:
    
    #find follow-up / next review section

    pattern = (
        r"^\s*(?:Follow-up|Follow Up|Next Review)\s*:?\s*$"
        r"(.*?)"
        r"(?=^\s*(?:Other Issues|Additional Notes|Clinical Summary|Conclusion)\s*:?\s*$|\Z)"
    )

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.DOTALL |re.MULTILINE
    )

    #if no follow-up section is found
    if not match:
        return None

    #get only the follow-up section
    followup = match.group(1).strip()

    #remove bullet/list symbols
    followup = followup.lstrip(
        "•-* "
    ).strip()

    #if section is empty
    if not followup:
        return None

    return followup