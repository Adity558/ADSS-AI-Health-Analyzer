from pathlib import Path
import requests


# =====================================
# Flask URL
# =====================================

FLASK_URL = "http://127.0.0.1:5000"


# =====================================
# PDF
# =====================================

PDF_PATH = Path(
    "uploads/reports"
)


# =====================================
# Find PDF
# =====================================

pdf_files = list(PDF_PATH.glob("*.pdf"))


if not pdf_files:

    print("ERROR: No PDF found.")

    raise SystemExit(1)


pdf_file = pdf_files[0]


print("=====================================")
print("FLASK REPORT TEST")
print("=====================================")

print(f"PDF: {pdf_file}")
print()


# =====================================
# Read PDF
# =====================================

with open(pdf_file, "rb") as file:

    file_bytes = file.read()


# =====================================
# Prepare multipart upload
# =====================================

files = {

    "file": (
        pdf_file.name,
        file_bytes,
        "application/pdf"
    )

}


# =====================================
# Send to Flask
# =====================================

print("Sending PDF to Flask...")
print(
    f"POST {FLASK_URL}/reports/analyze"
)
print()


try:

    response = requests.post(
        f"{FLASK_URL}/reports/analyze",
        files=files,
        timeout=300
    )


    print("HTTP STATUS:")
    print(response.status_code)

    print()

    print("RESPONSE:")

    try:

        print(response.json())

    except ValueError:

        print(response.text)


except Exception as error:

    print("ERROR:")
    print(type(error).__name__)
    print(error)