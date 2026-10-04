from flask import Blueprint, jsonify
from database import get_db_connection

suspicious_bp = Blueprint("suspicious", __name__)


@suspicious_bp.route("", methods=["GET"])
def get_suspicious_customers():

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                sc.id,
                sc.transaction_id,
                sc.customer_number,
                sc.customer_name,
                sc.nic,
                sc.suspicious_reason,
                sc.deposit_amount,
                sc.risk_level,
                sc.detected_at,
                sc.updated_at

            FROM suspicious_customers sc

            ORDER BY sc.updated_at DESC
        """

        cursor.execute(query)

        customers = cursor.fetchall()

        return jsonify({
            "success": True,
            "customers": customers
        }), 200

    except Exception as e:

        print(
            "Error loading suspicious customers:",
            e
        )

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()