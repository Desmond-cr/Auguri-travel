from typing import Any, Dict, List, Tuple


def _strip_str(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip()
    return value


def validate_contact(data: Dict[str, Any]) -> Tuple[bool, List[str], Dict[str, Any]]:
    name = _strip_str(data.get("name"))
    email = _strip_str(data.get("email"))
    message = _strip_str(data.get("message"))

    errors: List[str] = []
    if not name:
        errors.append("name is required")
    if not email:
        errors.append("email is required")
    if not message:
        errors.append("message is required")

    payload = {
        "name": name or "",
        "email": email or "",
        "message": message or "",
    }
    return len(errors) == 0, errors, payload


def validate_booking(data: Dict[str, Any]) -> Tuple[bool, List[str], Dict[str, Any]]:
    required = ["fullName", "email", "phone", "destination", "departureDate"]
    missing = [k for k in required if not _strip_str(data.get(k))]

    allowed = {
        "fullName",
        "email",
        "phone",
        "destination",
        "departureDate",
        "returnDate",
        "travelers",
        "travelClass",
        "specialRequests",
    }

    payload: Dict[str, Any] = {}
    for k in allowed:
        if k in data and data.get(k) is not None:
            payload[k] = _strip_str(data.get(k))

    # Keep defaults, but if frontend sends travelers/travelClass as numbers/other types,
    # normalize them into strings for WhatsApp + logging.
    payload.setdefault("returnDate", payload.get("returnDate", ""))

    if "travelers" in payload and payload.get("travelers") is not None:
        payload["travelers"] = str(payload.get("travelers"))
    payload.setdefault("travelers", "")

    payload.setdefault("travelClass", payload.get("travelClass", ""))
    if "travelClass" in payload and payload.get("travelClass") is not None:
        payload["travelClass"] = str(payload.get("travelClass"))

    payload.setdefault("specialRequests", payload.get("specialRequests", ""))

    if missing:
        return False, ["Missing required fields: " + ", ".join(missing)], payload
    return True, [], payload

