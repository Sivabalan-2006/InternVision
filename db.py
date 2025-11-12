import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/internworld_db")
client = MongoClient(MONGO_URI)
db = client["internworld_db"]

users_collection = db["users"]
