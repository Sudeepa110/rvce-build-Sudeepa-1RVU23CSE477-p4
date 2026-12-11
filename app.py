from pathlib import Path

from flask import Flask, jsonify, request

from logic import check_serviceability, load_pincodes, validate_inputs


app = Flask(__name__)
csv_path = Path(__file__).resolve().parent / "p4_pincodes.csv"
pincodes = load_pincodes(csv_path)


@app.get("/serviceability")
def serviceability():
    """Read query parameters and return a JSON response with an HTTP status."""
    pincode = request.args.get("pincode")
    cod_amount = request.args.get("cod_amount")

    try:
        amount = validate_inputs(pincode, cod_amount)
    except ValueError as error:
        # Null means eligibility was not evaluated because the input is invalid.
        return jsonify({
            "pincode": pincode,
            "serviceable": None,
            "cod_allowed": None,
            "reason": str(error),
        }), 400

    return jsonify(check_serviceability(pincode, amount, pincodes)), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
