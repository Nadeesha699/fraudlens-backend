from flask import Blueprint, jsonify, request

from database import get_db_connection

users_bp = Blueprint("users", __name__)


@users_bp.route("/staff", methods=["GET"])
def get_staff():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT
                id,
                employee_id,
                name,
                email,
                phone,
                role,
                status,
                created_at
            FROM users
            WHERE role = 'STAFF'
            ORDER BY created_at DESC
            """
        )

        staff = cursor.fetchall()

        return jsonify(staff), 200

    finally:
        cursor.close()
        connection.close()

@users_bp.route("/staff/<int:user_id>", methods=["GET"])
def get_staff_by_id(user_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT
                id,
                employee_id,
                name,
                email,
                phone,
                role,
                status,
                created_at
            FROM users
            WHERE id = %s
            AND role = 'STAFF'
            ORDER BY created_at DESC
            """,
            (user_id,)
        )

        staff = cursor.fetchone()

        return jsonify(staff), 200

    finally:
        cursor.close()
        connection.close()


@users_bp.route("/staff/update/status/<int:user_id>", methods=["PUT"])
def verify_staff(user_id):

    data = request.get_json()
    status = data.get("status")

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            UPDATE users
            SET status = %s
            WHERE id = %s
            AND role = 'STAFF'
            """,
            (status, user_id,)
        )

        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({
                "message": "Staff member not found"
            }), 404

        return jsonify({
            "message": "Staff status updated successfully"
        })

    finally:
        cursor.close()
        connection.close()


@users_bp.route("/staff/<int:user_id>", methods=["DELETE"])
def delete_staff(user_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            DELETE FROM users
            WHERE id = %s
            AND role = 'STAFF'
            """,
            (user_id,)
        )

        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({
                "message": "Staff member not found"
            }), 404

        return jsonify({
            "message": "Staff deleted successfully"
        })

    finally:
        cursor.close()
        connection.close()
        