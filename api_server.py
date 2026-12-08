
import os
from datetime import datetime

from flask import Flask, request, jsonify

from database import get_connection


app = Flask(__name__)


def check_token():
    expected_token = os.environ.get("pirate_token")
    provided_token = request.headers.get("X-pirate-token")

    if not expected_token or provided_token != expected_token:
        return False

    return True


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "ok": True,
        "service": "ORBIT API"
    })


@app.route("/api/workstations/checkin", methods=["POST"])
def workstation_checkin():

    if not check_token():
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Missing JSON data"}), 400

    computer_name = data.get("computer_name")

    if not computer_name:
        return jsonify({"error": "Computer name is required"}), 400

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO Workstations (
                computer_name,
                location,
                manufacturer,
                model,
                operating_system,
                os_version,
                processor,
                ram_gb,
                disk_total_gb,
                disk_free_gb,
                serial_number,
                ip_address,
                status,
                last_check_in
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s
            )
            ON DUPLICATE KEY UPDATE
                location = COALESCE(VALUES(location), location),
                manufacturer = VALUES(manufacturer),
                model = VALUES(model),
                operating_system = VALUES(operating_system),
                os_version = VALUES(os_version),
                processor = VALUES(processor),
                ram_gb = VALUES(ram_gb),
                disk_total_gb = VALUES(disk_total_gb),
                disk_free_gb = VALUES(disk_free_gb),
                serial_number = VALUES(serial_number),
                ip_address = VALUES(ip_address),
                status = 'Online',
                last_check_in = VALUES(last_check_in)
        """

        values = (
            computer_name,
            data.get("location"),
            data.get("manufacturer"),
            data.get("model"),
            data.get("operating_system"),
            data.get("os_version"),
            data.get("processor"),
            data.get("ram_gb"),
            data.get("disk_total_gb"),
            data.get("disk_free_gb"),
            data.get("serial_number"),
            data.get("ip_address"),
            "Online",
            datetime.now()
        )

        cursor.execute(query, values)
        connection.commit()

        return jsonify({
            "success": True,
            "message": "Workstation checked in successfully",
            "computer_name": computer_name
        })

    except Exception:
        app.logger.exception("Could not save workstation")

        return jsonify({
            "success": False,
            "error": "Database save failed"
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


if __name__ == "__main__":

    if not os.environ.get("pirate_token"):
        ## background i guess; the pirate token was this limited edition thing you could get
        ## in fortnite, & it would get you a bunch of items for free, but it was super hard to get
        ## i thought including it in my project would manifest it for me
        ## it did not
        raise RuntimeError(
            "Set the pirate_token environment variable first."
        )
    ## need to go to windows settings, edit enivornment vairables and add a new one with the credentials

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
