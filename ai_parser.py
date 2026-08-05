import re

def parse_task(description: str):
    original = description
    lower = description.lower()

    priority = "medium"

    if "urgent" in lower or "asap" in lower:
        priority = "high"
    elif "whenever" in lower or "low priority" in lower:
        priority = "low"

    due_date_hint = None

    date_keywords = [
        "today",
        "tomorrow",
        "next week",
        "next monday",
        "next tuesday",
        "next wednesday",
        "next thursday",
        "next friday",
        "next saturday",
        "next sunday",
        "monday",
        "tuesday",
        "wednesday",
        "thursday",
        "friday",
        "saturday",
        "sunday"
    ]

    matched_phrase = None

    for phrase in date_keywords:
        if phrase in lower:
            due_date_hint = phrase
            matched_phrase = phrase
            break

    title = original

    keywords = [
        "urgent",
        "asap",
        "whenever",
        "low priority"
    ]

    for word in keywords:
        title = re.sub(word, "", title, flags=re.IGNORECASE)

    if matched_phrase:
        title = re.sub(
            matched_phrase,
            "",
            title,
            flags=re.IGNORECASE
        )

    title = title.strip()

    if title == "":
        title = "Untitled task"

    return {
        "title": title,
        "priority": priority,
        "due_date_hint": due_date_hint
    }