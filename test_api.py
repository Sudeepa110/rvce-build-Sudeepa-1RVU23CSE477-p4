import json

import pytest

from app import app


@pytest.fixture
def client():
    """Make requests to Flask directly, without starting a web server."""
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


# Expected results come from ASSUMPTIONS.md and the supplied CSV.
# None means a missing query parameter or unevaluated eligibility.
@pytest.mark.parametrize(
    "case, pincode, amount, status, serviceable, cod_allowed, reason",
    [
        ("01_normal_amount", "560020", "1200", 200, True, True,
         "Delivery and COD are available."),
        ("02_below_limit", "560020", "4999", 200, True, True,
         "Delivery and COD are available."),
        ("03_exact_limit", "560020", "5000", 200, True, True,
         "Delivery and COD are available."),
        ("04_above_limit", "560020", "5001", 200, True, False,
         "COD amount exceeds the maximum limit of Rs. 5000."),
        ("05_conflicting_duplicates", "411001", "1200", 200, True, False,
         "COD is disabled for this pincode."),
        ("06_missing_limit", "411045", "1200", 200, True, False,
         "COD is unavailable because the maximum COD amount is missing."),
        ("07_delivery_unavailable", "560023", "1200", 200, False, False,
         "Delivery is not available for this pincode."),
        ("08_delivery_unavailable", "560999", "1200", 200, False, False,
         "Delivery is not available for this pincode."),
        ("09_cod_disabled", "560014", "1200", 200, True, False,
         "COD is disabled for this pincode."),
        ("10_unknown_pincode", "560034", "1200", 200, False, False,
         "Pincode is not available in the dataset."),
        ("11_five_digit_pincode", "56002", "1200", 400, None, None,
         "pincode must contain exactly six digits."),
        ("12_letters_in_pincode", "56002A", "1200", 400, None, None,
         "pincode must contain exactly six digits."),
        ("13_negative_amount", "560020", "-1", 400, None, None,
         "cod_amount must be greater than zero."),
        ("14_zero_amount", "560020", "0", 400, None, None,
         "cod_amount must be greater than zero."),
        ("15_non_numeric_amount", "560020", "abc", 400, None, None,
         "cod_amount must be numeric."),
        ("16_missing_pincode", None, "1200", 400, None, None,
         "pincode is required."),
        ("17_missing_amount", "560020", None, 400, None, None,
         "cod_amount is required."),
        ("18_nan_amount", "560020", "NaN", 400, None, None,
         "cod_amount must be a finite number."),
        ("18_infinite_amount", "560020", "Infinity", 400, None, None,
         "cod_amount must be a finite number."),
        ("19_repeated_underscores", "560020", "1__2", 400, None, None,
         "cod_amount must not contain underscores."),
        ("20_separator_underscore", "560020", "1_000", 400, None, None,
         "cod_amount must not contain underscores."),
        ("21_leading_underscore", "560020", "_1200", 400, None, None,
         "cod_amount must not contain underscores."),
        ("22_trailing_underscore", "560020", "1200_", 400, None, None,
         "cod_amount must not contain underscores."),
        ("23_valid_decimal", "560020", "1200.50", 200, True, True,
         "Delivery and COD are available."),
    ],
)
def test_serviceability(client, case, pincode, amount, status,
                       serviceable, cod_allowed, reason):
    """Compare each request with its expected HTTP status and complete JSON."""
    query = {}
    if pincode is not None:
        query["pincode"] = pincode
    if amount is not None:
        query["cod_amount"] = amount

    response = client.get("/serviceability", query_string=query)
    expected = {
        "pincode": pincode,
        "serviceable": serviceable,
        "cod_allowed": cod_allowed,
        "reason": reason,
    }
    actual = response.get_json()
    passed = response.status_code == status and actual == expected and response.is_json

    # Run pytest with -s to display these comparisons.
    print(f"\n{case}: {query}")
    print(f"Expected: HTTP {status}, {json.dumps(expected)}")
    print(f"Actual:   HTTP {response.status_code}, {json.dumps(actual)}")
    print("Result: PASS" if passed else "Result: FAIL")

    assert response.status_code == status
    assert response.is_json
    assert actual == expected
