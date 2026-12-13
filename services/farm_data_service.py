
from services.auth_service import get_authenticated_client


def load_profile():
    client = get_authenticated_client()
    user_id = client.auth.get_user().user.id

    result = (
        client.table("farmer_profiles")
        .select("*")
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )

    if result.data:
        return result.data[0]

    return {
        "user_id": user_id,
        "full_name": "",
        "location": "",
        "preferred_language": "English",
    }


def save_profile(full_name, location, language):
    client = get_authenticated_client()
    user_id = client.auth.get_user().user.id

    result = client.table("farmer_profiles").upsert({
        "user_id": user_id,
        "full_name": full_name.strip(),
        "location": location.strip(),
        "preferred_language": language,
    }).execute()

    return result.data[0] if result.data else None


def save_history(item):
    client = get_authenticated_client()
    user_id = client.auth.get_user().user.id

    record = {
        "user_id": user_id,
        "crop": str(item["crop"]),
        "location": str(item.get("location", "")),
        "growth_stage": str(item.get("stage", "")),
        "question": str(item["question"]),
        "language": str(item.get("language", "English")),
        "source": str(item.get("source", "ai")),
        "answer": item["answer"],
    }

    return client.table("farm_history").insert(record).execute()


def load_history(limit=100):
    client = get_authenticated_client()

    result = (
        client.table("farm_history")
        .select("*")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )

    return [
        {
            "time": row["created_at"],
            "crop": row["crop"],
            "location": row["location"],
            "stage": row["growth_stage"],
            "question": row["question"],
            "language": row["language"],
            "source": row["source"],
            "answer": row["answer"],
        }
        for row in result.data
    ]


def clear_history():
    client = get_authenticated_client()
    user_id = client.auth.get_user().user.id

    return (
        client.table("farm_history")
        .delete()
        .eq("user_id", user_id)
        .execute()
    )
