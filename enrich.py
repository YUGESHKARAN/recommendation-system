
from schema import authors_collection, memberships_collection, communities_collection


from bson import ObjectId
from datetime import datetime

def serialize(value):
    """Recursively convert ObjectId/datetime to JSON-safe strings."""
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, list):
        return [serialize(v) for v in value]
    if isinstance(value, dict):
        return {k: serialize(v) for k, v in value.items()}
    return value


def enrich_recommendations(current_email, tenant_id, recommended_emails):
    if not recommended_emails:
        return []

    current_author = authors_collection.find_one(
        {"email": current_email, "tenantId": tenant_id},
        {"_id": 1, "following": 1}
    )
    if not current_author:
        return []

    current_author_id = current_author["_id"]
    my_following = set(current_author.get("following", []))

    candidates = list(authors_collection.find(
        {"email": {"$in": recommended_emails}, "tenantId": tenant_id},
        {"authorname": 1, "email": 1, "profile": 1, "role": 1,
         "posts": 1, "followers": 1, "badges": 1}
    ))
    if not candidates:
        return []

    candidate_ids = [c["_id"] for c in candidates]

    my_memberships = list(memberships_collection.find(
        {"tenantId": tenant_id, "authorId": current_author_id},
        {"communityId": 1}
    ))
    my_community_ids = {str(m["communityId"]) for m in my_memberships}

    candidate_memberships = list(memberships_collection.find(
        {"tenantId": tenant_id, "authorId": {"$in": candidate_ids}},
        {"authorId": 1, "communityId": 1, "role": 1}
    ))

    community_ids = list({m["communityId"] for m in candidate_memberships})
    communities = list(communities_collection.find(
        {"_id": {"$in": community_ids}},
        {"name": 1}
    ))
    community_name_map = {str(c["_id"]): c["name"] for c in communities}

    memberships_by_author = {}
    for m in candidate_memberships:
        key = str(m["authorId"])
        memberships_by_author.setdefault(key, []).append(m)

    enriched = []
    for c in candidates:
        key = str(c["_id"])
        memberships = memberships_by_author.get(key, [])

        shared_coordinated = next(
            (m for m in memberships
             if str(m["communityId"]) in my_community_ids and m.get("role") == "coordinator"),
            None
        )
        shared_any = next(
            (m for m in memberships if str(m["communityId"]) in my_community_ids),
            None
        )
        # mutual_count = len(set(c.get("following", [])) & my_following)
        # people I follow who also follow the candidate
        mutual_count = len(my_following & set(c.get("followers", [])))

        reason = None
        if shared_coordinated:
            reason = {
                "type": "coordinates",
                "community": community_name_map.get(str(shared_coordinated["communityId"])),
            }
        elif shared_any:
            reason = {
                "type": "sharedCommunity",
                "community": community_name_map.get(str(shared_any["communityId"])),
            }
        elif mutual_count > 0:
            reason = {"type": "mutualFollowing", "count": mutual_count}

        enriched.append({
            "authorname": c.get("authorname"),
            "email": c.get("email"),
            "profile": c.get("profile"),
            "role": c.get("role"),
            "postCount": len(c.get("posts", [])),
            "badges": c.get("badges", []),
            "communities": [
                community_name_map.get(str(m["communityId"])) for m in memberships
            ],
            "reason": reason,
        })
        # print(f"[mutual] {c.get('authorname')} | my_following={len(my_following)} | candidate_followers={len(c.get('followers', []))} | mutual={mutual_count}")
       
    
    return serialize(enriched)