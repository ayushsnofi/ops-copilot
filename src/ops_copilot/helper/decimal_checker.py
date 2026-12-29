from decimal import Decimal


def to_json(o):
    return float(o) if isinstance(o,Decimal) else str(o)