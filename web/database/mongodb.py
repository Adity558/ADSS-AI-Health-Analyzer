from pymongo import MongoClient

# ============================================================
# MongoDB Configuration
# ============================================================

MONGO_URL = "mongodb://localhost:27017/"

client = MongoClient(
    MONGO_URL,
    serverSelectionTimeoutMS=5000
)

# ============================================================
# Test MongoDB Connection
# ============================================================

try:
    client.admin.command("ping")
    print("MongoDB connected successfully")

except Exception as error:
    print("MongoDB connection failed:")
    print(error)
    raise

# ============================================================
# Database
# ============================================================

db = client["health_analyzer"]

# ============================================================
# Collections
# ============================================================

users_collection = db["users"]

reports_collection = db["reports"]