import graphene
from db import users_collection
from bson import ObjectId

class UserType(graphene.ObjectType):
    id = graphene.String()
    name = graphene.String()
    email = graphene.String()
    age = graphene.Int()

class CreateUser(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        email = graphene.String(required=True)
        age = graphene.Int(required=True)

    ok = graphene.Boolean()
    user = graphene.Field(lambda: UserType)

    def mutate(self, info, name, email, age):
        
        user_data = {"name": name, "email": email, "age": age}
        result = users_collection.insert_one(user_data)
        user_data["_id"] = str(result.inserted_id)

        user = UserType(
            id=user_data["_id"],
            name=user_data["name"],
            email=user_data["email"],
            age=user_data["age"]
        )
        return CreateUser(ok=True, user=user)


class UpdateUser(graphene.Mutation):
    class Arguments:
        id = graphene.String(required=True)
        name = graphene.String()
        email = graphene.String()
        age = graphene.Int()

    ok = graphene.Boolean()
    user = graphene.Field(lambda: UserType)

    def mutate(self, info, id, name=None, email=None, age=None):
        update_data = {}
        if name:
            update_data["name"] = name
        if email:
            update_data["email"] = email
        if age:
            update_data["age"] = age

        users_collection.update_one({"_id": ObjectId(id)}, {"$set": update_data})
        user = users_collection.find_one({"_id": ObjectId(id)})

        if not user:
            return UpdateUser(ok=False, user=None)

        return UpdateUser(
            ok=True,
            user=UserType(
                id=str(user["_id"]),
                name=user["name"],
                email=user["email"],
                age=user["age"]
            )
        )
class UpdateUserByID(graphene.Mutation):
    class Arguments:
        id = graphene.String(required=True)      # User ID to update
        name = graphene.String()                 # Optional new name
        email = graphene.String()                # Optional new email
        age = graphene.Int()                     # Optional new age

    ok = graphene.Boolean()
    user = graphene.Field(lambda: UserType)
    message = graphene.String()

    
    def mutate(self, info, id, name=None, email=None, age=None):
        update_data = {}
        if name:
            update_data["name"] = name
        if email:
            update_data["email"] = email
        if age is not None:
            update_data["age"] = age

        result = users_collection.update_one(
            {"_id": ObjectId(id)},
            {"$set": update_data}
        )

        if result.matched_count == 0:
            return UpdateUserByID(ok=False, user=None, message="User not found")

        updated_user = users_collection.find_one({"_id": ObjectId(id)})
        return UpdateUserByID(ok=True, user=updated_user, message="User updated successfully")

class DeleteUser(graphene.Mutation):
    class Arguments:
        email = graphene.String(required=True)  # delete by email

    ok = graphene.Boolean()
    message = graphene.String()

    def mutate(self, info, email):
        result = users_collection.delete_one({"email": email})
        if result.deleted_count == 1:
            return DeleteUser(ok=True, message=f"User with email {email} deleted successfully")
        else:
            return DeleteUser(ok=False, message=f"User with email {email} not found")
class DeleteAllUsers(graphene.Mutation):
    ok = graphene.Boolean()
    message = graphene.String()

    
    def mutate(self, info):
        result = users_collection.delete_many({})  
        return DeleteAllUsers(ok=True, message=f"Deleted {result.deleted_count} users")




class Query(graphene.ObjectType):
    all_users = graphene.List(UserType)

    def resolve_all_users(self, info):
        users = []
        for user in users_collection.find():
            users.append(UserType(
                id=str(user["_id"]),
                name=user["name"],
                email=user["email"],
                age=user["age"]
            ))
        return users


class Mutation(graphene.ObjectType):
    create_user = CreateUser.Field()
    update_user = UpdateUser.Field()
    delete_user = DeleteUser.Field()
    delete_all_users = DeleteAllUsers.Field()
    update_user_by_id = UpdateUserByID.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)
