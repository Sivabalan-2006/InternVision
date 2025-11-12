from db import users_collection
from auth import hash_password, verify_password

def get_all_users():
    return list(users_collection.find({}, {"_id": 0, "password": 0}))

def get_user_by_id(uid):
    return users_collection.find_one({"id": uid}, {"_id": 0, "password": 0})

def get_user_by_email(email):
    return users_collection.find_one({"email": email})

def create_user(name, email, password):
    new_user = {
        "id": users_collection.count_documents({}) + 1,
        "name": name,
        "email": email,
        "password": hash_password(password),
    }
    users_collection.insert_one(new_user)
    return {k: v for k, v in new_user.items() if k != "password"}

def validate_user(email, password):
    user = get_user_by_email(email)
    if user and verify_password(password, user["password"]):
        return user
    return None

def delete_user(uid):
    result = users_collection.delete_one({"id": uid})
    return result.deleted_count > 0
