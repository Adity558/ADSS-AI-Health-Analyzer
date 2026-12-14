import re 
def extract_advice(text: str) -> list[str]:

    advice = []

    #find recommendation / doctor advice section
    pattern = (
        r"(?:Recommendations|Doctor Advice|Plan Recorded)"
        r"(.*?)"
        r"(?:Follow-up|Next Review|Other Issues|$)"
    )

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.DOTALL
    )

    #if no advice section is found
    if not match:
        return advice

    #get only advice section
    advice_section = match.group(1)

    #split into individual lines
    lines = advice_section.splitlines()

    for line in lines:

        item = line.strip()

        #remove bullet/list symbols
        item = item.lstrip(
            "•-* "
        ).strip()

        if item: 
            advice.append(item)

    return advice