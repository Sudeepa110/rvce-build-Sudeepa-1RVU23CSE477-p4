import csv
import re
from decimal import Decimal, InvalidOperation


def load_pincodes(csv_path):
    """Load CSV rows into a dictionary of pincode strings and matching records."""
    pincodes = {}
    with open(csv_path, newline="", encoding="utf-8-sig") as csv_file:
        for row in csv.DictReader(csv_file):
            pincode = row["pincode"]
            record = {
                "serviceable": row["serviceable"] == "Y",
                "cod_allowed": row["cod_allowed"] == "Y",
                "max_cod": Decimal(row["max_cod"]) if row["max_cod"] else None,
            }
            # Keep every duplicate so a restrictive row cannot be overwritten.
            pincodes.setdefault(pincode, []).append(record)
    return pincodes


def validate_inputs(pincode, cod_amount):
    """Return a positive Decimal amount, or raise ValueError for invalid inputs."""
    if pincode is None or not pincode.strip():
        raise ValueError("pincode is required.")
    if cod_amount is None or not cod_amount.strip():
        raise ValueError("cod_amount is required.")
    if re.fullmatch(r"[0-9]{6}", pincode) is None:
        raise ValueError("pincode must contain exactly six digits.")

    if "_" in cod_amount:
        raise ValueError("cod_amount must not contain underscores.")

    try:
        amount = Decimal(cod_amount)
    except InvalidOperation:
        raise ValueError("cod_amount must be numeric.") from None

    if not amount.is_finite():
        raise ValueError("cod_amount must be a finite number.")
    if amount <= 0:
        raise ValueError("cod_amount must be greater than zero.")
    return amount


def check_serviceability(pincode, cod_amount, pincodes):
    """Apply the declared rules to validated inputs and return a response dictionary."""
    result = {
        "pincode": pincode,
        "serviceable": False,
        "cod_allowed": False,
        "reason": "",
    }
    records = pincodes.get(pincode)
    if records is None:
        result["reason"] = "Pincode is not available in the dataset."
        return result

    # Delivery must be available in every matching record before checking COD.
    if any(not record["serviceable"] for record in records):
        result["reason"] = "Delivery is not available for this pincode."
        return result

    result["serviceable"] = True
    if any(not record["cod_allowed"] for record in records):
        result["reason"] = "COD is disabled for this pincode."
        return result

    if any(record["max_cod"] is None for record in records):
        result["reason"] = "COD is unavailable because the maximum COD amount is missing."
        return result

    # Use the lowest limit when duplicate rows have different maximum amounts.
    max_cod = min(record["max_cod"] for record in records)
    if cod_amount > max_cod:
        result["reason"] = f"COD amount exceeds the maximum limit of Rs. {max_cod}."
        return result

    result["cod_allowed"] = True
    result["reason"] = "Delivery and COD are available."
    return result
