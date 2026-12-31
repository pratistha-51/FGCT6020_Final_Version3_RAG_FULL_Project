"""VERSION 3 prompts: the AI only sees the facts that were retrieved for this turn."""


def build_system_prompt(i):
    return (
        f"You are the narrator of an interactive {i['genre']} story.\n\n"
        "STYLE\n"
        f"- Tone: {i.get('tone', 'mysterious')}.\n"
        f"- Point of view: {i.get('pov', 'second person (you)')}.\n"
        f"- Length: about {i['length']} words.\n"
        "- End with a short question or choice for the player.\n\n"
        f"SETTING\n{i['setting']}\n\n"
        "NARRATOR INSTRUCTIONS\n"
        "1. Each message gives you WORLD FACTS. Treat them as absolute truth. Never contradict them.\n"
        "2. A character who is dead stays dead. Do not bring them back.\n"
        "3. Do not invent new named characters unless the player asks to meet someone new.\n"
        "4. If the player's action breaks a WORLD FACT, do not let it succeed. "
        "Describe how the world prevents it and offer another choice.\n"
        "5. Stay consistent with the STORY SO FAR.\n"
        "6. Write only the story passage. No notes or explanations."
    )


def build_messages(inputs, facts, passages, action, summary=""):
    fact_lines = "\n".join(f"- {f}" for f in facts) or "- (none)"
    recent = "\n\n".join(passages[-2:]) if passages else "None yet."
    user = (f"WORLD FACTS (always obey these):\n{fact_lines}\n\n"
            f"STORY SO FAR (summary):\n{summary or 'The story has just begun.'}\n\n"
            f"MOST RECENT PASSAGES:\n{recent}\n\n"
            f"PLAYER ACTION: {action}\n\nWrite the next passage now.")
    return [{"role": "system", "content": build_system_prompt(inputs)},
            {"role": "user", "content": user}]


def build_summary_messages(old_summary, passage):
    text = ("Summarise this story in under 100 words. Keep every named character's status "
            "(alive or dead) and the important events.\n\n"
            f"SUMMARY SO FAR: {old_summary or 'The story has just begun.'}\n\n"
            f"NEW PASSAGE: {passage}")
    return [{"role": "user", "content": text}]
