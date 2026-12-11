# Pincode Serviceability API

This project checks whether delivery is available for a pincode and whether cash on delivery (COD) is allowed for an order amount. It uses Python, Flask and Python's built-in `csv` module. The data comes from `p4_pincodes.csv`.

## Features

- Checks delivery and COD separately.
- Keeps pincodes as strings and requires exactly six digits.
- Uses the more restrictive information when a pincode has duplicate CSV records.
- Checks delivery availability before COD permission and the COD limit.
- Allows an amount equal to the maximum COD limit.
- Rejects missing, empty, non-numeric, zero, negative and non-finite amounts.
- Rejects underscores in amounts, including `1__2` and `1_000`.
- Supports valid integer and decimal amounts.
- Returns a reason explaining each result.

The ten declared decisions are in [ASSUMPTIONS.md](ASSUMPTIONS.md).

## Architecture

The request follows this path:

```text
Browser request -> app.py -> logic.py -> JSON response
```

`app.py` loads the CSV when the application starts. It builds the CSV path from the location of `app.py`, so loading does not depend on the terminal's working directory.

| Function | What it does |
|---|---|
| `load_pincodes(csv_path)` | Reads the CSV and groups matching rows by pincode, keeping duplicates. |
| `validate_inputs(pincode, cod_amount)` | Checks the inputs and returns the amount as a `Decimal`, or raises a validation error. |
| `check_serviceability(pincode, cod_amount, pincodes)` | Applies the delivery and COD rules and returns a result dictionary. |
| `serviceability()` | Reads the query parameters and returns JSON with the appropriate HTTP status. |

`Decimal` keeps amount comparisons exact. The underscore check happens before conversion because `Decimal` would otherwise remove underscores from the input.

## Folder structure

```text
rvce-build-Sudeepa-1RVU23CSE477-p4/
|-- app.py              # Flask endpoint and request handling
|-- logic.py            # CSV loading, validation and business rules
|-- p4_pincodes.csv      # Original data, copied without changes
|-- ASSUMPTIONS.md       # Ten declared assumptions
|-- test_api.py          # 24 automated API tests
|-- requirements.txt    # Flask and pytest dependencies
|-- .gitignore          # Excludes environments, caches and temporary files
|-- README.md           # Project guide
`-- SUBMIT.md           # Submission details and development experience
```

## Installation and running

Python must be installed. The project was run using Python 3.13.

Open a terminal in the project folder. On Windows PowerShell, create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
pip install -r requirements.txt
```

Start the application:

```powershell
python app.py
```

Open this exact URL on the computer running the application:

[http://127.0.0.1:5000/serviceability?pincode=560020&cod_amount=1200](http://127.0.0.1:5000/serviceability?pincode=560020&cod_amount=1200)

If the existing virtual environment is not activated, you can run the same steps with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\.venv\Scripts\python.exe app.py`.

Press `Ctrl+C` to stop the server. After changing application code or CSV data, stop and restart it. Debug mode is off, so the running server does not reload changes automatically.

## API examples

Endpoint: `GET /serviceability`

Both query parameters are required:

| Parameter | Meaning | Example |
|---|---|---|
| `pincode` | Exactly six digits, kept as a string | `560020` |
| `cod_amount` | A positive, finite amount without underscores | `1200.50` |

For `?pincode=560020&cod_amount=1200`, the API returns HTTP 200:

```json
{
  "pincode": "560020",
  "serviceable": true,
  "cod_allowed": true,
  "reason": "Delivery and COD are available."
}
```

For `?pincode=560020&cod_amount=5001`, it returns HTTP 200. Delivery remains available, but COD is rejected:

```json
{
  "pincode": "560020",
  "serviceable": true,
  "cod_allowed": false,
  "reason": "COD amount exceeds the maximum limit of Rs. 5000."
}
```

For `?pincode=560020&cod_amount=1__2`, it returns HTTP 400:

```json
{
  "pincode": "560020",
  "serviceable": null,
  "cod_allowed": null,
  "reason": "cod_amount must not contain underscores."
}
```

`null` means the input was invalid, so eligibility was not evaluated. Valid requests return HTTP 200 even when delivery or COD is unavailable. An unknown pincode returns both flags as `false` with a reason stating that it is not in the dataset.

## Testing

Run the automated tests from the project folder:

```powershell
python -m pytest -q
```

To display the expected response, actual response and PASS/FAIL result for every case:

```powershell
python -m pytest test_api.py -q -s
```

The tests use Flask's test client, so the server does not need to be running. They check status codes and all four JSON fields. All 24 tests passed after the underscore validation fix. Coverage includes COD boundaries, conflicting CSV records, missing limits, unavailable delivery, unknown pincodes, invalid inputs, four underscore cases and a valid decimal amount.

## Current limitation

Duplicate query parameters currently use the first value. No policy has been declared for rejecting or combining them, so this behavior has been left unchanged. The duplicate CSV record rule is separate from this.
