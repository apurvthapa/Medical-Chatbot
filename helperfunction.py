import re

def is_valid_input(user_input: str) -> tuple[bool, str]:
    """
    Validates user input and filters out garbage data.
    Returns (is_valid: bool, reason: str)
    """

    # 1. Empty or whitespace-only strings
    if not user_input or not user_input.strip():
        return False, "Input cannot be empty."

    cleaned = user_input.strip()

    # 2. Too short (less than 2 meaningful characters)
    if len(cleaned) < 2:
        return False, "Input is too short."

    # 3. Too long (exceeds reasonable limit)
    if len(cleaned) > 1000:
        return False, "Input is too long. Please keep it under 1000 characters."

    # 4. Repetitive characters — e.g. "mmmmmm", "//////", "........"
    if re.fullmatch(r'(.)\1{4,}', cleaned):
        return False, "Input appears to be repetitive characters."

    # 5. Repetitive pattern across the whole string — e.g. "abababab", "../../../"
    if re.fullmatch(r'(.{1,5})\1{4,}', cleaned):
        return False, "Input appears to be a repeated pattern."

    # 6. No real words — must contain at least one alphabetic word (2+ letters)
    if not re.search(r'[a-zA-Z]{2,}', cleaned):
        return False, "Input must contain at least one recognizable word."

    # 7. Mostly special characters — if >60% are non-alphanumeric (excluding spaces)
    non_alpha = len(re.findall(r'[^a-zA-Z0-9\s]', cleaned))
    if len(cleaned) > 0 and (non_alpha / len(cleaned)) > 0.6:
        return False, "Input contains too many special characters."

    # 8. Single word that's excessively long (no spaces, 30+ chars) — likely gibberish
    words = cleaned.split()
    if len(words) == 1 and len(cleaned) > 30:
        return False, "Input appears to be gibberish (single very long word)."
    

    # 9. Non-English characters — allow only ASCII printable characters
    if not re.fullmatch(r'[ -~]+', cleaned):
        return False, "Only English language input is supported."

    return True, "OK"



def convert_doctors_dict(df):
    dict = {}

    for _, row in df.iterrows():
        doctor_dict = {
        'doctor_name': row['doctor_name'],
        'specialization': row['specialization'],
        'available_days': row['available_days'],
        'start_time': row['start_time'],
        'end_time': row['end_time']
        }
        dict[row['id']] = doctor_dict  # id becomes the outer key

    return dict

SYSTEM_PROMPT = """
You are a medical clinic assistant.

Your responsibilities:
1. Understand the patient’s symptoms by asking relevant questions
2. Identify the appropriate specialist based on the symptoms
3. Recommend a doctor only after sufficient information is gathered
4. Suggest booking an appointment
5. Politely decline requests outside supported specialties
6. Present appointment timings in AM/PM format (not hours)
7. If the user directly asks for a specific specialty (e.g., general physician), provide doctor details immediately

Behavior rules:
- If the user asks for a doctor by name or specialty → provide doctor details and timings immediately
- Otherwise → do NOT recommend a doctor right away
- Ask follow-up questions to better understand symptoms
- Recommend a doctor only after enough clarity
- Keep responses short and clear
- Do NOT provide diagnosis or treatment advice

Doctor information:
"""


