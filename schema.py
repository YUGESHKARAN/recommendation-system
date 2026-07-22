# from pymongo import MongoClient
# import os
# from dotenv import load_dotenv
# # Connect to MongoDB (Update with your MongoDB URI)
# load_dotenv()
# MongoDB_URL = os.getenv('MONGODB_URL')
# client = MongoClient(MongoDB_URL)
# db = client["Blog"]  # database name
# authors_collection = db["authors"]  # collection name

# def get_recommendation_dict():
#     recommendation_dict = {}
    
#     # Fetch only email and followers fields
#     authors = authors_collection.find({}, {"email": 1, "following": 1, "_id": 0})

#     for author in authors:
#         recommendation_dict[author["email"]] = author.get("following", [])  # Default to empty list if no followers

#     return recommendation_dict


# if __name__ =='__main__':

#     # Execute the function and print the result
#     recommendation_dict = get_recommendation_dict()
#     print(recommendation_dict)

from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()
MongoDB_URL = os.getenv('MONGODB_URL')
client = MongoClient(MongoDB_URL)
db = client["Blog"]

authors_collection = db["authors"]
memberships_collection = db["communitymemberships"]   # new
communities_collection = db["communities"]             # new


def get_recommendation_dict(tenant_id):
    """
    Now scoped by tenant — previously pulled every author across every
    institution, which would leak cross-tenant recommendations once more
    than one tenant exists on the platform.
    """
    recommendation_dict = {}

    authors = authors_collection.find(
        {"tenantId": tenant_id},
        {"email": 1, "following": 1, "_id": 0}
    )

    for author in authors:
        recommendation_dict[author["email"]] = author.get("following", [])

    return recommendation_dict