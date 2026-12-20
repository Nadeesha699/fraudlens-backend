# from flask import Blueprint, request, jsonify
# import pandas as pd

# from database import get_db_connection

# uploads_bp = Blueprint("uploads", __name__)

# @uploads_bp.route("", methods=["POST"])
# def upload_excel():

#     conn = None
#     cursor = None

#     try:


#         if "file" not in request.files:
#             return jsonify({
#                 "success": False,
#                 "error": "No file uploaded"
#             }), 400

#         file = request.files["file"]
#         user_id = request.form.get("id")

#         if file.filename == "":
#             return jsonify({
#                 "success": False,
#                 "error": "No file selected"
#             }), 400


#         try:

#             df = pd.read_excel(
#                 file,
#                 engine="openpyxl"
#             )

#         except Exception as e:

#             return jsonify({
#                 "success": False,
#                 "error": f"Unable to read Excel file: {str(e)}"
#             }), 400



#         required_columns = [
#             "Customer Number",
#             "Name",
#             "NIC",
#             "Deposit Amount"
#         ]

#         missing_columns = [
#             column
#             for column in required_columns
#             if column not in df.columns
#         ]

#         if missing_columns:

#             return jsonify({
#                 "success": False,
#                 "error": "Missing Excel columns",
#                 "missing_columns": missing_columns
#             }), 400



#         if df.empty:

#             return jsonify({
#                 "success": False,
#                 "error": "Excel file contains no records"
#             }), 400


#         conn = get_db_connection()

#         cursor = conn.cursor(
#             dictionary=True
#         )

#         results = []

#         # 6. PROCESS EACH ROW

#         for index, row in df.iterrows():

#             excel_row = index + 2

#             # GET EXCEL DATA

#             customer_number = str(
#                 row["Customer Number"]
#             ).strip()

#             customer_name = str(
#                 row["Name"]
#             ).strip()

#             nic = str(
#                 row["NIC"]
#             ).strip()

#             # VALIDATE DEPOSIT

#             try:

#                 deposit_amount = float(
#                     row["Deposit Amount"]
#                 )

#             except (ValueError, TypeError):

#                 results.append({

#                     "row": excel_row,

#                     "customer_number":
#                         customer_number,

#                     "name":
#                         customer_name,

#                     "nic":
#                         nic,

#                     "deposit_amount":
#                         None,

#                     "status":
#                         "INVALID",

#                     "risk_level":
#                         None,

#                     "reason":
#                         "Invalid deposit amount"

#                 })

#                 continue

#             # VALIDATION

#             if not customer_number:

#                 results.append({

#                     "row": excel_row,

#                     "customer_number":
#                         "",

#                     "name":
#                         customer_name,

#                     "nic":
#                         nic,

#                     "deposit_amount":
#                         deposit_amount,

#                     "status":
#                         "INVALID",

#                     "risk_level":
#                         None,

#                     "reason":
#                         "Customer Number is required"

#                 })

#                 continue

#             if not customer_name:

#                 results.append({

#                     "row": excel_row,

#                     "customer_number":
#                         customer_number,

#                     "name":
#                         "",

#                     "nic":
#                         nic,

#                     "deposit_amount":
#                         deposit_amount,

#                     "status":
#                         "INVALID",

#                     "risk_level":
#                         None,

#                     "reason":
#                         "Customer Name is required"

#                 })

#                 continue

#             if not nic:

#                 results.append({

#                     "row": excel_row,

#                     "customer_number":
#                         customer_number,

#                     "name":
#                         customer_name,

#                     "nic":
#                         "",

#                     "deposit_amount":
#                         deposit_amount,

#                     "status":
#                         "INVALID",

#                     "risk_level":
#                         None,

#                     "reason":
#                         "NIC is required"

#                 })

#                 continue

#             # 7. CHECK PREVIOUS SUSPICIOUS ACTIVITY

#             cursor.execute(
#                 """
#                 SELECT
#                     id,
#                     risk_level
#                 FROM suspicious_customers
#                 WHERE customer_number = %s
#                    OR nic = %s
#                 ORDER BY detected_at DESC
#                 LIMIT 1
#                 """,
#                 (
#                     customer_number,
#                     nic
#                 )
#             )

#             previous_suspicious = cursor.fetchone()

#             already_suspicious = (
#                 previous_suspicious is not None
#             )

#             # 8. SAVE TRANSACTION

#             cursor.execute(
#                 """
#                 INSERT INTO transactions (
#                     customer_number,
#                     customer_name,
#                     nic,
#                     transaction_type,
#                     amount,
#                     user_id

#                 )
#                 VALUES ( 
#                     %s,
#                     %s,
#                     %s,
#                     'DEPOSIT',
#                     %s,
#                     %s
#                 )
#                 """,
#                 (
#                     customer_number,
#                     customer_name,
#                     nic,
#                     deposit_amount,
#                     user_id
#                 )
#             )

#             transaction_id = cursor.lastrowid

#             # 9. DETERMINE SUSPICIOUS STATUS

#             amount_suspicious = (
#                 deposit_amount > 100000
#             )

#             # 10. BUILD SUSPICIOUS REASON

#             reasons = []

#             if already_suspicious:

#                 reasons.append(
#                     "Customer has previous suspicious activity"
#                 )

#             if amount_suspicious:

#                 reasons.append(
#                     "Deposit amount greater than 100,000"
#                 )

#             # 11. SUSPICIOUS CUSTOMER

#             if already_suspicious or amount_suspicious:

#                 reason = " and ".join(reasons)

#                 cursor.execute(
#                     """
#                     INSERT INTO suspicious_customers (
#                         transaction_id,
#                         customer_number,
#                         customer_name,
#                         nic,
#                         suspicious_reason,
#                         deposit_amount,
#                         risk_level
#                     )
#                     VALUES (
#                         %s,
#                         %s,
#                         %s,
#                         %s,
#                         %s,
#                         %s,
#                         'HIGH'
#                     )
#                     """,
#                     (
#                         transaction_id,
#                         customer_number,
#                         customer_name,
#                         nic,
#                         reason,
#                         deposit_amount
#                     )
#                 )

#                 suspicious_id = cursor.lastrowid

#                 # RESULT

#                 results.append({

#                     "row":
#                         excel_row,

#                     "transaction_id":
#                         transaction_id,

#                     "suspicious_id":
#                         suspicious_id,

#                     "customer_number":
#                         customer_number,

#                     "name":
#                         customer_name,

#                     "nic":
#                         nic,

#                     "deposit_amount":
#                         deposit_amount,

#                     "status":
#                         "SUSPICIOUS",

#                     "risk_level":
#                         "HIGH",

#                     "reason":
#                         reason

#                 })

#             # 12. NORMAL CUSTOMER

#             else:

#                 results.append({

#                     "row":
#                         excel_row,

#                     "transaction_id":
#                         transaction_id,

#                     "customer_number":
#                         customer_number,

#                     "name":
#                         customer_name,

#                     "nic":
#                         nic,

#                     "deposit_amount":
#                         deposit_amount,

#                     "status":
#                         "NORMAL",

#                     "risk_level":
#                         "LOW",

#                     "reason":
#                         None

#                 })


#         conn.commit()


#         # 14. SUMMARY

#         total_records = len(results)

#         suspicious_count = sum(
#             1
#             for item in results
#             if item["status"] == "SUSPICIOUS"
#         )

#         normal_count = sum(
#             1
#             for item in results
#             if item["status"] == "NORMAL"
#         )

#         invalid_count = sum(
#             1
#             for item in results
#             if item["status"] == "INVALID"
#         )


#         return jsonify({

#             "success": True,

#             "message":
#                 "Excel processed successfully",

#             "summary": {

#                 "total":
#                     total_records,

#                 "normal":
#                     normal_count,

#                 "suspicious":
#                     suspicious_count,

#                 "invalid":
#                     invalid_count

#             },

#             "results":
#                 results

#         }), 200



#     except Exception as e:

#         if conn:
#             conn.rollback()

#         print(
#             "Excel upload error:",
#             e
#         )

#         return jsonify({

#             "success": False,

#             "error":
#                 str(e)

#         }), 500

  

#     finally:

#         if cursor:
#             cursor.close()

#         if conn:
#             conn.close()


from flask import Blueprint, request, jsonify
import pandas as pd

from database import get_db_connection

uploads_bp = Blueprint("uploads", __name__)


@uploads_bp.route("", methods=["POST"])
def upload_excel():

    conn = None
    cursor = None

    try:

        # 1. CHECK UPLOADED FILE

        if "file" not in request.files:
            return jsonify({
                "success": False,
                "error": "No file uploaded"
            }), 400

        file = request.files["file"]
        user_id = request.form.get("id")

        if file.filename == "":
            return jsonify({
                "success": False,
                "error": "No file selected"
            }), 400

        # 2. READ EXCEL FILE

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

        # 3. CHECK REQUIRED COLUMNS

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

        # 4. CHECK EMPTY EXCEL FILE

        if df.empty:

            return jsonify({
                "success": False,
                "error": "Excel file contains no records"
            }), 400

        # 5. DATABASE CONNECTION

        conn = get_db_connection()

        cursor = conn.cursor(
            dictionary=True
        )

        results = []

        # 6. PROCESS EACH EXCEL ROW

        for index, row in df.iterrows():

            excel_row = index + 2

            # GET EXCEL DATA

            customer_number = (
                str(row["Customer Number"]).strip()
                if pd.notna(row["Customer Number"])
                else ""
            )

            customer_name = (
                str(row["Name"]).strip()
                if pd.notna(row["Name"])
                else ""
            )

            nic = (
                str(row["NIC"]).strip()
                if pd.notna(row["NIC"])
                else ""
            )

            # 7. VALIDATE DEPOSIT AMOUNT

            try:

                deposit_amount = float(
                    row["Deposit Amount"]
                )

                if pd.isna(deposit_amount) or deposit_amount < 0:
                    raise ValueError("Invalid deposit amount")

            except (ValueError, TypeError):

                results.append({

                    "row": excel_row,

                    "customer_number": customer_number,

                    "name": customer_name,

                    "nic": nic,

                    "deposit_amount": None,

                    "status": "INVALID",

                    "risk_level": None,

                    "reason": "Invalid deposit amount"

                })

                continue

            # 8. VALIDATE CUSTOMER DETAILS

            if not customer_number:

                results.append({

                    "row": excel_row,

                    "customer_number": "",

                    "name": customer_name,

                    "nic": nic,

                    "deposit_amount": deposit_amount,

                    "status": "INVALID",

                    "risk_level": None,

                    "reason": "Customer Number is required"

                })

                continue

            if not customer_name:

                results.append({

                    "row": excel_row,

                    "customer_number": customer_number,

                    "name": "",

                    "nic": nic,

                    "deposit_amount": deposit_amount,

                    "status": "INVALID",

                    "risk_level": None,

                    "reason": "Customer Name is required"

                })

                continue

            if not nic:

                results.append({

                    "row": excel_row,

                    "customer_number": customer_number,

                    "name": customer_name,

                    "nic": "",

                    "deposit_amount": deposit_amount,

                    "status": "INVALID",

                    "risk_level": None,

                    "reason": "NIC is required"

                })

                continue

            # 9. CHECK PREVIOUS SUSPICIOUS ACTIVITY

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

            # 10. SAVE TRANSACTION

            cursor.execute(
                """
                INSERT INTO transactions (
                    customer_number,
                    customer_name,
                    nic,
                    transaction_type,
                    amount,
                    user_id
                )
                VALUES (
                    %s,
                    %s,
                    %s,
                    'DEPOSIT',
                    %s,
                    %s
                )
                """,
                (
                    customer_number,
                    customer_name,
                    nic,
                    deposit_amount,
                    user_id
                )
            )

            transaction_id = cursor.lastrowid

            # 11. CHECK HIGH DEPOSIT AMOUNT

            amount_suspicious = (
                deposit_amount > 100000000
            )

            # 12. BUILD SUSPICIOUS REASON

            reasons = []

            if already_suspicious:

                reasons.append(
                    "Customer has previous suspicious activity"
                )

            if amount_suspicious:

                reasons.append(
                    "Deposit amount greater than 100,000,000"
                )

            # 13. DETERMINE RISK LEVEL

            if already_suspicious:

                risk_level = "HIGH"

            elif amount_suspicious:

                risk_level = "MEDIUM"

            else:

                risk_level = "LOW"

            # 14. SAVE SUSPICIOUS CUSTOMER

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
                        %s
                    )
                    """,
                    (
                        transaction_id,
                        customer_number,
                        customer_name,
                        nic,
                        reason,
                        deposit_amount,
                        risk_level
                    )
                )

                suspicious_id = cursor.lastrowid

                # SUSPICIOUS CUSTOMER RESULT

                results.append({

                    "row": excel_row,

                    "transaction_id": transaction_id,

                    "suspicious_id": suspicious_id,

                    "customer_number": customer_number,

                    "name": customer_name,

                    "nic": nic,

                    "deposit_amount": deposit_amount,

                    "status": "SUSPICIOUS",

                    "risk_level": risk_level,

                    "reason": reason

                })

            # 15. NORMAL CUSTOMER

            else:

                results.append({

                    "row": excel_row,

                    "transaction_id": transaction_id,

                    "customer_number": customer_number,

                    "name": customer_name,

                    "nic": nic,

                    "deposit_amount": deposit_amount,

                    "status": "NORMAL",

                    "risk_level": "LOW",

                    "reason": None

                })

        # 16. COMMIT DATABASE CHANGES

        conn.commit()

        # 17. GENERATE SUMMARY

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

        # 18. RETURN RESPONSE

        return jsonify({

            "success": True,

            "message": "Excel processed successfully",

            "summary": {

                "total": total_records,

                "normal": normal_count,

                "suspicious": suspicious_count,

                "invalid": invalid_count

            },

            "results": results

        }), 200

    # 19. ERROR HANDLING

    except Exception as e:

        if conn:
            conn.rollback()

        print(
            "Excel upload error:",
            e
        )

        return jsonify({

            "success": False,

            "error": str(e)

        }), 500

    # 20. CLOSE DATABASE CONNECTION

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()

