# P4 Pincode Serviceability API

Repository: [rvce-build-Sudeepa-1RVU23CSE477-p4](https://github.com/Sudeepa110/rvce-build-Sudeepa-1RVU23CSE477-p4)

## How to run

Open a terminal in the project folder with Python installed and the project's virtual environment activated, if using one. Install the dependencies:

```powershell
pip install -r requirements.txt
```

Run the application:

```powershell
python app.py
```

Open this exact URL in a browser on the same computer:

[http://127.0.0.1:5000/serviceability?pincode=560020&cod_amount=1200](http://127.0.0.1:5000/serviceability?pincode=560020&cod_amount=1200)

This example returns HTTP 200 with delivery and COD both allowed. The data is loaded from `p4_pincodes.csv` beside `app.py`. See [README.md](README.md) for virtual environment setup and testing instructions.

## My first prompt

Tool used: **Codex**. This was my first API implementation request, reproduced verbatim:

```text
Read the following three files completely before starting:

- P4_Pincode_serviceability_API.md
- p4_pincodes.csv
- ASSUMPTIONS.md

Build a complete working Pincode Serviceability API according to the problem statement and the 10 assumptions I have already declared.



I am a beginner in backend development and must independently explain and modify the code during a technical interview. Keep the implementation as simple as possible.



**Technology stack:**

- Python
- Flask
- Python's built-in csv module



**Implementation requirements:**

1. Create a GET /serviceability endpoint that accepts pincode and cod_amount as query parameters.
2. Return a JSON response containing pincode, serviceable, cod_allowed and reason.
3. Load the actual CSV file using a path relative to the project directory.
4. Treat pincodes as strings.
5. Implement all 10 assumptions exactly as written in ASSUMPTIONS.md.
6. Handle conflicting duplicate records, missing COD limits, conflicting serviceability flags and maximum COD limits.
7. Validate missing parameters, invalid pincodes, non-numeric amounts, negative amounts and zero amounts.
8. Use appropriate HTTP status codes and meaningful error messages.
9. Keep delivery serviceability and COD eligibility separate.
10. Use simple functions, meaningful variable names and short comments.
11. Separate API request handling from business logic.
12. Do not hardcode responses for individual pincodes. Apply general rules to the CSV data.



**File structure:**

- app.py — Flask endpoint and request handling.
- logic.py — CSV loading, validation and business logic.
- requirements.txt — Dependencies.
- .gitignore — Unnecessary files to exclude.



**Restrictions:**

- Do not change ASSUMPTIONS.md.
- Do not introduce additional business assumptions without asking me.
- Do not modify the original CSV file.
- Do not use a database, Streamlit, frontend framework, external API or unnecessary dependencies.
- Do not use complex classes or design patterns.
- Do not create Git commits automatically.

Run the application and verify that the endpoint works.



After implementation, briefly explain every function, its purpose, inputs and outputs.



Stop after completing the implementation. I will review the code before moving to testing.
```

## Assumptions I made

1. **Duplicate pincodes:** Pincode 411001 appears twice with different COD permissions. I decided to use the more restrictive record because it is better to reject COD than incorrectly promise COD to a customer.
2. **Missing COD limit:** For pincode 411045, COD is enabled, but the maximum COD amount is missing. I decided not to allow COD because the maximum permitted amount is unknown. Delivery will still be available if the pincode is serviceable.
3. **Delivery availability:** Pincodes 560023 and 560999 have COD enabled even though delivery is unavailable. I decided to check serviceability first because COD is not possible if the order cannot be delivered.
4. **COD permission:** Pincode 560014 has a maximum COD amount of Rs. 25,000, but COD is disabled. I decided to give priority to the COD permission because having an amount limit does not necessarily mean COD is currently available.
5. **Maximum COD amount:** For pincode 560020, the maximum COD amount is Rs. 5,000. I decided to allow COD when the order amount is exactly Rs. 5,000 because the maximum limit is inclusive.
6. **Unknown pincodes:** Pincode 560034 is not present in the dataset. For such pincodes, I decided to return serviceability as false with a reason stating that the pincode is not available in the dataset.
7. **Input validation:** A valid pincode must contain exactly six digits. Invalid pincodes, negative amounts and non-numeric amounts will return a validation error.
8. **Zero COD amount:** I decided to treat zero as an invalid COD amount because COD requires a positive amount to be collected at the time of delivery.
9. **Missing inputs:** If either the pincode or COD amount is missing, I decided to return a validation error rather than assume a default value.
10. **Amount exceeding COD limit:** If the order amount exceeds the maximum COD limit, I decided to reject only COD while keeping delivery available. This allows the customer to choose another payment method.

## One thing the AI got wrong and how I caught it

The initial implementation used Decimal to convert the COD amount. All 19 initial tests passed, but during additional edge-case testing, Codex found that an invalid input like 1__2 was accepted as 12. I verified this behaviour and asked Codex to add validation before converting the amount.

After the fix, all 24 automated tests passed.

## One bug I hit and how I fixed it

Even after fixing the validation code, I noticed that the API was still accepting the invalid amount in my browser. With Codex's help, I identified that the Flask server was still running the old code. After restarting the server, I tested the same URL again and confirmed that it returned HTTP 400.

## What I would do with more time

- Handle duplicate query parameters.
- Use a database instead of CSV for larger datasets.
- Add logging to track requests and errors.
- Add more edge-case tests.
