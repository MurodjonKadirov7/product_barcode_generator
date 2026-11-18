# -*- coding: utf-8 -*-
"""Pure barcode-standard helpers (check digits, lengths, validation).

Kept free of ORM dependencies so the logic is easy to unit-test and reuse.
"""

# Total length (including the check digit) for each supported standard.
STANDARD_LENGTHS = {
    "ean13": 13,
    "ean8": 8,
    "upca": 12,
}

# Number of "body" digits = total length minus the single check digit.
def body_length(standard):
    return STANDARD_LENGTHS[standard] - 1


def _weighted_check_digit(body, odd_weight, even_weight):
    """Generic GS1 modulo-10 check digit.

    Positions are numbered from 1 at the LEFT of the body.
    `odd_weight` applies to positions 1,3,5...; `even_weight` to 2,4,6...
    Returns the check digit as a string.
    """
    total = 0
    for idx, ch in enumerate(body):
        digit = int(ch)
        weight = odd_weight if (idx % 2 == 0) else even_weight
        total += digit * weight
    return str((10 - (total % 10)) % 10)


def ean13_check_digit(body12):
    """EAN-13: odd positions weight 1, even positions weight 3."""
    return _weighted_check_digit(body12, odd_weight=1, even_weight=3)


def ean8_check_digit(body7):
    """EAN-8: odd positions weight 3, even positions weight 1."""
    return _weighted_check_digit(body7, odd_weight=3, even_weight=1)


def upca_check_digit(body11):
    """UPC-A: odd positions weight 3, even positions weight 1."""
    return _weighted_check_digit(body11, odd_weight=3, even_weight=1)


CHECK_DIGIT_FUNCS = {
    "ean13": ean13_check_digit,
    "ean8": ean8_check_digit,
    "upca": upca_check_digit,
}


def compute_check_digit(standard, body):
    """Dispatch to the right check-digit function for a standard."""
    func = CHECK_DIGIT_FUNCS.get(standard)
    if not func:
        raise ValueError("No check-digit function for standard %r" % standard)
    expected_body_len = body_length(standard)
    if len(body) != expected_body_len or not body.isdigit():
        raise ValueError(
            "Standard %s requires a %d-digit numeric body, got %r"
            % (standard, expected_body_len, body)
        )
    return func(body)


def is_valid(standard, barcode):
    """Validate a full barcode string against a standard."""
    total_len = STANDARD_LENGTHS.get(standard)
    if not total_len:
        return False
    if not barcode or len(barcode) != total_len or not barcode.isdigit():
        return False
    return compute_check_digit(standard, barcode[:-1]) == barcode[-1]
