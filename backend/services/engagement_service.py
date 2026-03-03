def combine_engagement(head, emotion):

    label = head.get("state") if isinstance(head, dict) else None

    # fallback simple logic
    if not label:
        emo = emotion.get("emotion", "").lower()
        if "happy" in emo:
            label = "Likely Engaged"
        elif "sad" in emo or "neutral" in emo:
            label = "Possibly Unengaged"
        else:
            label = "Unknown"

    return {
        "label": label,
        "head_turns": head.get("head_turns"),
        "shallow_count": head.get("shallow_count")
    }
