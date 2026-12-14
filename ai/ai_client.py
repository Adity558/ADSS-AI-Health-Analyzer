# import os

# from dotenv import load_dotenv
# from groq import Groq

# # ==========================================
# # Load Environment Variables
# # ==========================================

# load_dotenv()

# # ==========================================
# # API Key
# # ==========================================

# GROQ_API_KEY = os.getenv("api_key")

# if not GROQ_API_KEY:
#     raise ValueError(
#         "GROQ_API_KEY is not configured in the .env file."
#     )

# # ==========================================
# # Shared Groq Client
# # ==========================================

# client = Groq(
#     api_key=GROQ_API_KEY
# )


import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY is not configured in the .env file."
    )

client = Groq(api_key=GROQ_API_KEY)