import re

import spacy

from spacy.matcher import Matcher

from app.schema.processed_schema import ProcessedResponse

nlp = spacy.load("es_core_news_sm")

matcher = Matcher(nlp.vocab)

NUMBER_WORDS = {
    "un": 1,
    "una": 1,
    "uno": 1,
    "dos": 2,
    "tres": 3,
    "cuatro": 4,
    "cinco": 5,
    "seis": 6,
    "siete": 7,
    "ocho": 8,
    "nueve": 9,
    "diez": 10
}

EQUIPMENT = {
    "parlante": "parlante",
    "parlantes": "parlante",

    "micrófono": "micrófono",
    "micrófonos": "micrófono",
    "microfono": "micrófono",
    "microfonos": "micrófono",

    "laptop": "laptop",
    "laptops": "laptop",

    "proyector": "proyector",
    "proyectores": "proyector",

    "drone": "drone",
    "drones": "drone",
    
    "escaneres": "escaneres",
    "escaner": "escaner",
}

equipment_pattern = [
    {
        "LOWER": {
            "IN": list(NUMBER_WORDS.keys())
        },
        "OP": "?"
    },
    {
        "LIKE_NUM": True,
        "OP": "?"
    },
    {
        "LEMMA": {
            "IN": EQUIPMENT
        }
    }
]

#matcher.add("EQUIPMENT", [equipment_pattern])

def normalize_text(text: str) -> str:
    text = text.replace("\\", "")

    text = text.replace("*", "")

    text = text.replace("\r", "")

    text = re.sub(r"\n+", "\n", text)

    return text.strip()


def extract_field(field: str, text: str) -> str | None:
    pattern = rf"^{field}\s*:?\s*(.+)$"

    match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)

    if not match:
        return None

    value = match.group(1).strip()

    return value or None

def extract_request_text(text: str) -> str | None:
    pattern = r"^Solicitud\s*:\s*(.+)$"

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.MULTILINE
    )

    if not match:
        return None

    value = match.group(1).strip()

    return value or None


def parse_quantity(value: str) -> int:
    value = value.lower().strip()

    if value.isdigit():
        return int(value)

    return NUMBER_WORDS.get(value, 1)


def extract_equipment(text: str | None) -> list[str]:
    if not text:
        return []

    doc = nlp(text)

    equipment_list: list[str] = []

    for index, token in enumerate(doc):
        token_value = token.text.lower()

        if token_value not in EQUIPMENT:
            continue

        equipment_name = EQUIPMENT[token_value]

        quantity = 1

        if index > 0:
            previous_token = doc[index - 1]

            previous_value = (
                previous_token.text
                .lower()
                .strip()
            )

            if (
                previous_token.like_num
                or previous_value in NUMBER_WORDS
            ):
                quantity = parse_quantity(
                    previous_value
                )

        for _ in range(quantity):
            equipment_list.append(
                equipment_name
            )

    return equipment_list

def extract_codes(text: str) -> list[str]:
    pattern = r"\b[A-Z]{2,}\d{2,}\b"

    return re.findall(
        pattern,
        text.upper()
    )

def extract_inventory_text(text: str) -> str:
    pattern = r"Inventario\s*:\s*(.*)"

    match = re.search(
        pattern,
        text,
        flags=re.IGNORECASE | re.DOTALL
    )

    if not match:
        return ""

    return match.group(1).strip()

def get_status(customer: str | None, event: str | None, equip: str | None, code_equip: str | None) -> tuple[str, int]:
    information = [
        customer,
        event,
        equip,
        code_equip
    ]

    if all(information):
        return "Completo", 1

    return "Incompleto", 0

def process_tasklists(teamwork_data: dict) -> list[ProcessedResponse]:
    processed_requests: list[ProcessedResponse] = []

    number = 1

    tasklists = teamwork_data.get("tasklists", [])

    for tasklist in tasklists:
        group_id = tasklist.get("id")

        description = tasklist.get("description", "")

        description = normalize_text(description)

        customer = extract_field("Cliente", description)

        event = extract_field("Evento", description)

        request_text = extract_request_text(description)

        equipment = extract_equipment(request_text)

        inventory_text = extract_inventory_text(description)

        codes = extract_codes(inventory_text)

        if not equipment:
            status_name, status = get_status(
                customer=customer,
                event=event,
                equip=None,
                code_equip=None
            )

            processed_requests.append(
                ProcessedResponse(
                    number=number,
                    group_id=group_id,
                    customer=customer,
                    event=event,
                    equipment=None,
                    equipment_code=None,
                    status_name=status_name,
                    status=status
                )
            )

            number += 1

            continue

        for index, equipment_name in enumerate(equipment):
            code_equip = None

            if index < len(codes):
                code_equip = codes[index]

            equip = f"1 {equipment_name}"

            status_name, status = get_status(
                customer=customer,
                event=event,
                equip=equip,
                code_equip=code_equip
            )

            processed_requests.append(
                ProcessedResponse(
                    number=number,
                    group_id=group_id,
                    customer=customer,
                    event=event,
                    equipment=equip,
                    equipment_code=code_equip,
                    status_name=status_name,
                    status=status
                )
            )

            number += 1

    return processed_requests