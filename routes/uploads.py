from flask import Blueprint, request, jsonify
import pandas as pd

from database import get_db_connection

uploads_bp = Blueprint("uploads", __name__)


# @customers_bp.route("", methods=["POST"])
# def create_customer():

#     data = request.get_json()

#     customer_number = data.get("customer_number")
#     name = data.get("name")
#     nic = data.get("nic")
#     phone = data.get("phone")
#     email = data.get("email")
#     address = data.get("address")

#     if not customer_number or not name:
#         return jsonify({
#             "message": "Customer number and name are required"
#         }), 400

#     connection = get_db_connection()

#     if not connection:
#         return jsonify({
#             "message": "Database connection failed"
#         }), 500

#     cursor = connection.cursor(dictionary=True)

#     try:

#         cursor.execute(
#             """
#             INSERT INTO customers
#             (
#                 customer_number,
#                 name,
#                 nic,
#                 phone,
#                 email,
#                 address,
#                 created_by
#             )
#             VALUES (%s, %s, %s, %s, %s, %s, %s)
#             """,
#             (
#                 customer_number,
#                 name,
#                 nic,
#                 phone,
#                 email,
#                 address,
#                 request.user["user_id"]
#             )
#         )

#         connection.commit()

#         return jsonify({
#             "message": "Customer registered successfully"
#         }), 201

#     except Exception as error:

#         connection.rollback()

#         return jsonify({
#             "message": str(error)
#         }), 400

#     finally:
#         cursor.close()
#         connection.close()


# @customers_bp.route("", methods=["GET"])
# def get_customers():

#     connection = get_db_connection()

#     if not connection:
#         return jsonify({
#             "message": "Database connection failed"
#         }), 500

#     cursor = connection.cursor(dictionary=True)

#     try:

#         cursor.execute(
#             """
#             SELECT
#                 c.id,
#                 c.customer_number,
#                 c.name,
#                 c.nic,
#                 c.phone,
#                 c.email,
#                 c.address,
#                 c.status,
#                 c.created_at,
#                 u.name AS created_by_name
#             FROM customers c
#             LEFT JOIN users u
#                 ON c.created_by = u.id
#             ORDER BY c.created_at DESC
#             """
#         )

#         customers = cursor.fetchall()

#         return jsonify(customers), 200

#     finally:
#         cursor.close()
#         connection.close()


# @customers_bp.route("/<int:customer_id>", methods=["GET"])
# def get_customer(customer_id):

#     connection = get_db_connection()

#     cursor = connection.cursor(dictionary=True)

#     try:

#         cursor.execute(
#             """
#             SELECT
#                 id,
#                 customer_number,
#                 name,
#                 nic,
#                 phone,
#                 email,
#                 address,
#                 status,
#                 created_by,
#                 created_at,
#                 updated_at
#             FROM customers
#             WHERE id = %s
#             """,
#             (customer_id,)
#         )

#         customer = cursor.fetchone()

#         if not customer:
#             return jsonify({
#                 "message": "Customer not found"
#             }), 404

#         return jsonify(customer), 200

#     finally:
#         cursor.close()
#         connection.close()

# @customers_bp.route("/<int:customer_id>/full-profile", methods=["GET"])
# def get_customer_full_profile(customer_id):

#     conn = None
#     cursor = None

#     try:

#         conn = get_db_connection()

#         cursor = conn.cursor(dictionary=True)

#         # CUSTOMER INFORMATION

#         cursor.execute(
#             """
#             SELECT
#                 id,
#                 customer_number,
#                 name,
#                 nic,
#                 phone,
#                 email,
#                 address,
#                 status,
#                 created_at,
#                 updated_at
#             FROM customers
#             WHERE id = %s
#             """,
#             (customer_id,)
#         )

#         customer = cursor.fetchone()

#         if not customer:

#             return jsonify({
#                 "error": "Customer not found"
#             }), 404

#         # SUSPICIOUS HISTORY

#         cursor.execute(
#             """
#             SELECT
#                 id,
#                 transaction_id,
#                 deposit_amount,
#                 suspicious_reason,
#                 risk_level,
#                 status,
#                 updated_at
#             FROM suspicious_customers
#             WHERE customer_id = %s
#             """,
#             (customer_id,)
#         )

#         suspicious_records = cursor.fetchall()

#         # TRANSACTION HISTORY

#         cursor.execute(
#             """
#             SELECT
#                 id,
#                 transaction_type,
#                 amount,
#                 transaction_date,
#                 created_at
#             FROM transactions
#             WHERE customer_id = %s
#             ORDER BY transaction_date DESC
#             """,
#             (customer_id,)
#         )

#         transactions = cursor.fetchall()

#         # PROFILE SUMMARY

#         total_transactions = len(transactions)

#         total_transaction_amount = sum(
#             float(transaction["amount"] or 0)
#             for transaction in transactions
#         )

#         suspicious_count = len(suspicious_records)


#         return jsonify({

#             "customer": customer,

#             "summary": {
#                 "total_transactions": total_transactions,
#                 "total_transaction_amount": total_transaction_amount,
#                 "suspicious_count": suspicious_count
#             },

#             "suspicious_records": suspicious_records,

#             "transactions": transactions

#         }), 200


#     except Exception as e:

#         print("FULL PROFILE ERROR:", str(e))

#         return jsonify({
#             "error": "Failed to retrieve customer profile",
#             "details": str(e)
#         }), 500


#     finally:

#         if cursor:
#             cursor.close()

#         if conn:
#             conn.close()




# @uploads_bp.route("", methods=["POST"])
# def upload_excel():

#     try:

#         # Check file

#         if "file" not in request.files:

#             return jsonify({
#                 "error": "No file uploaded"
#             }), 400


#         file = request.files["file"]


#         if file.filename == "":

#             return jsonify({
#                 "error": "No file selected"
#             }), 400


#         # Read Excel

#         df = pd.read_excel(
#             file,
#             engine="openpyxl"
#         )


#         # Required columns

#         required_columns = [
#             "Customer Number",
#             "Name",
#             "NIC",
#             "Deposit Amount"
#         ]


#         for column in required_columns:

#             if column not in df.columns:

#                 return jsonify({
#                     "error":
#                     f"Missing Excel column: {column}"
#                 }), 400


#         conn = get_db_connection()

#         cursor = conn.cursor(
#             dictionary=True
#         )


#         results = []


#         for _, row in df.iterrows():

#             customer_number = str(
#                 row["Customer Number"]
#             ).strip()


#             nic = str(
#                 row["NIC"]
#             ).strip()


#             deposit_amount = float(
#                 row["Deposit Amount"]
#             )

#             # FIND CUSTOMER

#             cursor.execute(
#                 """
#                 SELECT *
#                 FROM customers
#                 WHERE customer_number = %s
#                 OR nic = %s
#                 LIMIT 1
#                 """,
#                 (
#                     customer_number,
#                     nic
#                 )
#             )


#             customer = cursor.fetchone()

#             # CUSTOMER NOT FOUND

#             if not customer:

#                 results.append({

#                     "customer_number":
#                     customer_number,

#                     "name":
#                     row["Name"],

#                     "deposit_amount":
#                     deposit_amount,

#                     "status":
#                     "Customer Not Found"

#                 })

#                 continue

#             # SAVE TRANSACTION

#             cursor.execute(
#                 """
#                 INSERT INTO transactions (
#                     customer_id,
#                     transaction_type,
#                     amount
#                 )

#                 VALUES (
#                     %s,
#                     'DEPOSIT',
#                     %s
#                 )
#                 """,
#                 (
#                     customer["id"],
#                     deposit_amount
#                 )
#             )


#             transaction_id = cursor.lastrowid

#             # SUSPICIOUS CHECK

#             if deposit_amount > 100000:


#                 cursor.execute(
#                     """
#                     SELECT id
#                     FROM suspicious_customers

#                     WHERE customer_id = %s

#                     AND deposit_amount = %s

#                     LIMIT 1
#                     """,
#                     (
#                         customer["id"],
#                         deposit_amount
#                     )
#                 )


#                 existing_suspicious = (
#                     cursor.fetchone()
#                 )


#                 # Avoid duplicate suspicious record

#                 if not existing_suspicious:

#                     cursor.execute(
#                         """
#                         INSERT INTO suspicious_customers (

#                             customer_id,
#                             transaction_id,
#                             customer_number,
#                             suspicious_reason,
#                             deposit_amount,
#                             risk_level,
#                             status

#                         )

#                         VALUES (

#                             %s,
#                             %s,
#                             %s,
#                             %s,
#                             %s,
#                             'HIGH',
#                             'PENDING'

#                         )
#                         """,
#                         (
#                             (
#     customer["id"],
#     transaction_id,
#     customer["customer_number"],
#     "Deposit amount greater than 100,000",
#     deposit_amount
# )
#                         )
#                     )


#                 results.append({

#                     "customer_number":
#                     customer_number,

#                     "name":
#                     customer["name"],

#                     "deposit_amount":
#                     deposit_amount,

#                     "status":
#                     "SUSPICIOUS",

#                     "risk_level":
#                     "HIGH",

#                     "reason":
#                     "Deposit amount greater than 100,000"

#                 })


#             else:

#                 results.append({

#                     "customer_number":
#                     customer_number,

#                     "name":
#                     customer["name"],

#                     "deposit_amount":
#                     deposit_amount,

#                     "status":
#                     "NORMAL",

#                     "risk_level":
#                     "LOW"

#                 })


#         # Save database changes

#         conn.commit()


#         cursor.close()

#         conn.close()


#         return jsonify({

#             "message":
#             "Excel processed successfully",

#             "results":
#             results

#         }), 200


#     except Exception as e:

#         return jsonify({

#             "error":
#             str(e)

#         }), 500  

# @customers_bp.route("/<int:customer_id>", methods=["PUT"])
# def update_customer(customer_id):

#   conn = None
#   cursor = None

#   try:

#       data = request.get_json()


#       name = data.get("name")
#       customer_number = data.get(
#           "customer_number"
#       )
#       nic = data.get("nic")
#       phone = data.get("phone")
#       email = data.get("email")
#       address = data.get("address")
#       status = data.get("status")

#       # VALIDATION

#       if not name or not customer_number:

#           return jsonify({
#               "error":
#                   "Name and customer number are required"
#           }), 400


#       valid_statuses = [
#           "PENDING",
#           "VERIFIED",
#           "REJECTED"
#       ]


#       if status not in valid_statuses:

#           return jsonify({
#               "error":
#                   "Invalid customer status"
#           }), 400


#       conn = get_db_connection()

#       cursor = conn.cursor(
#           dictionary=True
#       )

#       # CHECK CUSTOMER EXISTS

#       cursor.execute(
#           """
#           SELECT id
#           FROM customers
#           WHERE id = %s
#           """,
#           (customer_id,)
#       )


#       customer = cursor.fetchone()


#       if not customer:

#           return jsonify({
#               "error":
#                   "Customer not found"
#           }), 404

#       # CHECK DUPLICATE CUSTOMER NUMBER

#       cursor.execute(
#           """
#           SELECT id
#           FROM customers
#           WHERE customer_number = %s
#           AND id != %s
#           """,
#           (
#               customer_number,
#               customer_id
#           )
#       )


#       duplicate_customer = (
#           cursor.fetchone()
#       )


#       if duplicate_customer:

#           return jsonify({
#               "error":
#                   "Customer number already exists"
#           }), 400

#       # UPDATE CUSTOMER

#       cursor.execute(
#           """
#           UPDATE customers

#           SET

#               name = %s,

#               customer_number = %s,

#               nic = %s,

#               phone = %s,

#               email = %s,

#               address = %s,

#               status = %s,

#               updated_at = CURRENT_TIMESTAMP

#           WHERE id = %s
#           """,
#           (

#               name.strip(),

#               customer_number.strip(),

#               nic.strip()
#               if nic else None,

#               phone.strip()
#               if phone else None,

#               email.strip()
#               if email else None,

#               address.strip()
#               if address else None,

#               status,

#               customer_id

#           )
#       )


#       conn.commit()


#       return jsonify({

#           "message":
#               "Customer updated successfully",

#           "customer_id":
#               customer_id

#       }), 200


#   except Exception as e:

#       if conn:
#           conn.rollback()


#       return jsonify({

#           "error":
#               str(e)

#       }), 500


#   finally:

#       if cursor:
#           cursor.close()

#       if conn:
#           conn.close()

@uploads_bp.route("", methods=["POST"])
def upload_excel():

    conn = None
    cursor = None

    try:

        # =====================================================
        # 1. CHECK FILE
        # =====================================================

        if "file" not in request.files:
            return jsonify({
                "success": False,
                "error": "No file uploaded"
            }), 400

        file = request.files["file"]

        if file.filename == "":
            return jsonify({
                "success": False,
                "error": "No file selected"
            }), 400

        # =====================================================
        # 2. READ EXCEL
        # =====================================================

        try:

            df = pd.read_excel(
                file,
                engine="openpyxl"
            )

        except Exception as e:

            return jsonify({
                "success": False,
                "error": f"Unable to read Excel file: {str(e)}"
            }), 400

        # =====================================================
        # 3. REQUIRED COLUMNS
        # =====================================================

        required_columns = [
            "Customer Number",
            "Name",
            "NIC",
            "Deposit Amount"
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:

            return jsonify({
                "success": False,
                "error": "Missing Excel columns",
                "missing_columns": missing_columns
            }), 400

        # =====================================================
        # 4. CHECK EMPTY FILE
        # =====================================================

        if df.empty:

            return jsonify({
                "success": False,
                "error": "Excel file contains no records"
            }), 400

        # =====================================================
        # 5. DATABASE CONNECTION
        # =====================================================

        conn = get_db_connection()

        cursor = conn.cursor(
            dictionary=True
        )

        results = []

        # =====================================================
        # 6. PROCESS EACH ROW
        # =====================================================

        for index, row in df.iterrows():

            excel_row = index + 2

            # -------------------------------------------------
            # GET EXCEL DATA
            # -------------------------------------------------

            customer_number = str(
                row["Customer Number"]
            ).strip()

            customer_name = str(
                row["Name"]
            ).strip()

            nic = str(
                row["NIC"]
            ).strip()

            # -------------------------------------------------
            # VALIDATE DEPOSIT
            # -------------------------------------------------

            try:

                deposit_amount = float(
                    row["Deposit Amount"]
                )

            except (ValueError, TypeError):

                results.append({

                    "row": excel_row,

                    "customer_number":
                        customer_number,

                    "name":
                        customer_name,

                    "nic":
                        nic,

                    "deposit_amount":
                        None,

                    "status":
                        "INVALID",

                    "risk_level":
                        None,

                    "reason":
                        "Invalid deposit amount"

                })

                continue

            # =================================================
            # VALIDATION
            # =================================================

            if not customer_number:

                results.append({

                    "row": excel_row,

                    "customer_number":
                        "",

                    "name":
                        customer_name,

                    "nic":
                        nic,

                    "deposit_amount":
                        deposit_amount,

                    "status":
                        "INVALID",

                    "risk_level":
                        None,

                    "reason":
                        "Customer Number is required"

                })

                continue

            if not customer_name:

                results.append({

                    "row": excel_row,

                    "customer_number":
                        customer_number,

                    "name":
                        "",

                    "nic":
                        nic,

                    "deposit_amount":
                        deposit_amount,

                    "status":
                        "INVALID",

                    "risk_level":
                        None,

                    "reason":
                        "Customer Name is required"

                })

                continue

            if not nic:

                results.append({

                    "row": excel_row,

                    "customer_number":
                        customer_number,

                    "name":
                        customer_name,

                    "nic":
                        "",

                    "deposit_amount":
                        deposit_amount,

                    "status":
                        "INVALID",

                    "risk_level":
                        None,

                    "reason":
                        "NIC is required"

                })

                continue

            # =================================================
            # 7. CHECK PREVIOUS SUSPICIOUS ACTIVITY
            # =================================================

            cursor.execute(
                """
                SELECT
                    id,
                    risk_level
                FROM suspicious_customers
                WHERE customer_number = %s
                   OR nic = %s
                ORDER BY detected_at DESC
                LIMIT 1
                """,
                (
                    customer_number,
                    nic
                )
            )

            previous_suspicious = cursor.fetchone()

            already_suspicious = (
                previous_suspicious is not None
            )

            # =================================================
            # 8. SAVE TRANSACTION
            # =================================================

            cursor.execute(
                """
                INSERT INTO transactions (
                    customer_number,
                    customer_name,
                    nic,
                    transaction_type,
                    amount
                )
                VALUES (
                    %s,
                    %s,
                    %s,
                    'DEPOSIT',
                    %s
                )
                """,
                (
                    customer_number,
                    customer_name,
                    nic,
                    deposit_amount
                )
            )

            transaction_id = cursor.lastrowid

            # =================================================
            # 9. DETERMINE SUSPICIOUS STATUS
            # =================================================

            amount_suspicious = (
                deposit_amount > 100000
            )

            # =================================================
            # 10. BUILD SUSPICIOUS REASON
            # =================================================

            reasons = []

            if already_suspicious:

                reasons.append(
                    "Customer has previous suspicious activity"
                )

            if amount_suspicious:

                reasons.append(
                    "Deposit amount greater than 100,000"
                )

            # =================================================
            # 11. SUSPICIOUS CUSTOMER
            # =================================================

            if already_suspicious or amount_suspicious:

                reason = " and ".join(reasons)

                cursor.execute(
                    """
                    INSERT INTO suspicious_customers (
                        transaction_id,
                        customer_number,
                        customer_name,
                        nic,
                        suspicious_reason,
                        deposit_amount,
                        risk_level
                    )
                    VALUES (
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        'HIGH'
                    )
                    """,
                    (
                        transaction_id,
                        customer_number,
                        customer_name,
                        nic,
                        reason,
                        deposit_amount
                    )
                )

                suspicious_id = cursor.lastrowid

                # ---------------------------------------------
                # RESULT
                # ---------------------------------------------

                results.append({

                    "row":
                        excel_row,

                    "transaction_id":
                        transaction_id,

                    "suspicious_id":
                        suspicious_id,

                    "customer_number":
                        customer_number,

                    "name":
                        customer_name,

                    "nic":
                        nic,

                    "deposit_amount":
                        deposit_amount,

                    "status":
                        "SUSPICIOUS",

                    "risk_level":
                        "HIGH",

                    "reason":
                        reason

                })

            # =================================================
            # 12. NORMAL CUSTOMER
            # =================================================

            else:

                results.append({

                    "row":
                        excel_row,

                    "transaction_id":
                        transaction_id,

                    "customer_number":
                        customer_number,

                    "name":
                        customer_name,

                    "nic":
                        nic,

                    "deposit_amount":
                        deposit_amount,

                    "status":
                        "NORMAL",

                    "risk_level":
                        "LOW",

                    "reason":
                        None

                })

        # =====================================================
        # 13. COMMIT
        # =====================================================

        conn.commit()

        # =====================================================
        # 14. SUMMARY
        # =====================================================

        total_records = len(results)

        suspicious_count = sum(
            1
            for item in results
            if item["status"] == "SUSPICIOUS"
        )

        normal_count = sum(
            1
            for item in results
            if item["status"] == "NORMAL"
        )

        invalid_count = sum(
            1
            for item in results
            if item["status"] == "INVALID"
        )

        # =====================================================
        # 15. RESPONSE
        # =====================================================

        return jsonify({

            "success": True,

            "message":
                "Excel processed successfully",

            "summary": {

                "total":
                    total_records,

                "normal":
                    normal_count,

                "suspicious":
                    suspicious_count,

                "invalid":
                    invalid_count

            },

            "results":
                results

        }), 200

    # =========================================================
    # ERROR
    # =========================================================

    except Exception as e:

        if conn:
            conn.rollback()

        print(
            "Excel upload error:",
            e
        )

        return jsonify({

            "success": False,

            "error":
                str(e)

        }), 500

    # =========================================================
    # CLOSE CONNECTION
    # =========================================================

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()
