from collections import defaultdict

from app.schema.document_schema import DocumentData, EquipmentDetail

def build_documents(requests: list) -> list[DocumentData]:
    groups = defaultdict(list)

    for request in requests:
        groups[request.group_id].append(request)

    documents = []

    for group_requests in groups.values():
        if any(request.status == 0 for request in group_requests):
            continue

        document = build_document(group_requests)

        documents.append(document)

    return documents

def build_document(group_requests):
    customer = group_requests[0].customer
    event = group_requests[0].event
    equipments = build_equipment(group_requests)

    return DocumentData(group_id=group_requests[0].group_id, customer=customer, event=event, equipments=equipments)

def build_equipment(group_requests):

    grouped = defaultdict(list)

    for request in group_requests:
        if not request.equipment:
            continue

        equipment = request.equipment.replace("1 ", "")

        grouped[equipment].append(request.equipment_code)

    equipments = []

    for equipment, codes in grouped.items():
        equipments.append(EquipmentDetail(equipment=equipment, codes=codes, quantity=len(codes)))

    return equipments