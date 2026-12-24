
import os
from typing import Literal

import psycopg
from dotenv import load_dotenv
from langchain_core.tools import tool

load_dotenv()


def get_connection():

    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


@tool
def get_leave_balance(
    employee_id: str,
    leave_type: Literal[
        "casual",
        "sick",
        "earned",
        "optional_holidays",
        "all"
    ] = "all"
) -> dict:
    """
    Get the leave balance of an employee.

    Use this tool when an employee asks about their
    remaining casual, sick, earned leave or optional holidays.

    The backend must provide the authenticated employee ID.
    """

    conn = get_connection()

    try:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    employee_id,
                    casual_left,
                    sick_left,
                    earned_left,
                    optional_holidays_left
                FROM employees
                WHERE employee_id = %s
                """,
                (employee_id,)
            )

            employee = cur.fetchone()

            if employee is None:
                return {
                    "success": False,
                    "message": "Employee not found."
                }

            balances = {
    "casual": float(employee[1]),
    "sick": float(employee[2]),
    "earned": float(employee[3]),
    "optional_holidays": int(employee[4])
}

            if leave_type == "all":
                return {
                    "success": True,
                    "employee_id": employee[0],
                    "leave_balance": balances
                }

            return {
                "success": True,
                "employee_id": employee[0],
                "leave_type": leave_type,
                "remaining": balances[leave_type]
            }

    finally:
        conn.close()

@tool
def list_holidays(
    office: Literal["Chennai", "Bengaluru"],
    month: int | None = None,
    year: int = 2027
) -> list:
    """
    Get company holidays for an office.
    Optionally filter by month and year.
    """

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            query = """
                SELECT date, holiday, office, type
                FROM holidays
                WHERE (office = %s OR office = 'both')
                AND EXTRACT(YEAR FROM date) = %s
            """

            params = [office, year]

            if month is not None:
                query += " AND EXTRACT(MONTH FROM date) = %s"
                params.append(month)

            query += " ORDER BY date"

            cur.execute(query, params)

            holidays = cur.fetchall()

            return [
                {
                    "date": str(row[0]),
                    "holiday": row[1],
                    "office": row[2],
                    "type": row[3]
                }
                for row in holidays
            ]

    finally:
        conn.close()

@tool
def apply_leave(
    employee_id: str,
    leave_type: Literal["casual", "sick", "earned"],
    start_date: str,
    end_date: str,
    reason: str
) -> dict:
    """
    Validate and prepare a leave application.
    Do not save the request until employee confirmation.
    """

    from datetime import date

    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except ValueError:
        return {
            "success": False,
            "message": "Invalid date format. Use YYYY-MM-DD."
        }

    if end < start:
        return {
            "success": False,
            "message": "End date cannot be before start date."
        }

    if start < date.today():
        return {
            "success": False,
            "message": "Cannot apply for past dates."
        }

    if not reason.strip():
        return {
            "success": False,
            "message": "Please provide a reason."
        }

    days = (end - start).days + 1

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT casual_left, sick_left, earned_left
                FROM employees
                WHERE employee_id = %s
                """,
                (employee_id,)
            )

            employee = cur.fetchone()

            if employee is None:
                return {
                    "success": False,
                    "message": "Employee not found."
                }

            balances = {
                "casual": employee[0],
                "sick": employee[1],
                "earned": employee[2]
            }

            if balances[leave_type] < days:
                return {
                    "success": False,
                    "message": "Insufficient leave balance."
                }

            return {
                "success": True,
                "status": "awaiting_confirmation",
                "employee_id": employee_id,
                "leave_type": leave_type,
                "start_date": start_date,
                "end_date": end_date,
                "days": days,
                "reason": reason,
                "message": "Please confirm your leave application."
            }

    finally:
        conn.close()




def confirm_leave_application(application: dict) -> dict:
    """
    Confirm a leave application and save it to the database.
    Prevent duplicate or overlapping pending leave requests.
    """

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # Step 1: Get employee details and lock employee row
            cur.execute(
                """
                SELECT casual_left, sick_left, earned_left
                FROM employees
                WHERE employee_id = %s
                FOR UPDATE
                """,
                (application["employee_id"],)
            )

            employee = cur.fetchone()

            if employee is None:
                return {
                    "success": False,
                    "message": "Employee not found"
                }

            # Step 2: Check leave balance
            balances = {
                "casual": float(employee[0]),
                "sick": float(employee[1]),
                "earned": float(employee[2])
            }

            leave_type = application["leave_type"]
            days = application["days"]

            if balances[leave_type] < days:
                return {
                    "success": False,
                    "message": "Insufficient leave balance"
                }

            # Step 3: Check for duplicate or overlapping pending requests
            cur.execute(
                """
                SELECT request_id
                FROM leave_requests
                WHERE employee_id = %s
                  AND status = 'pending'
                  AND start_date <= %s
                  AND end_date >= %s
                LIMIT 1
                """,
                (
                    application["employee_id"],
                    application["end_date"],
                    application["start_date"]
                )
            )

            existing_request = cur.fetchone()

            if existing_request:
                return {
                    "success": False,
                    "message": (
                        "You already have a pending leave request "
                        f"(Request ID: {existing_request[0]}) "
                        "for overlapping dates."
                    )
                }

            # Step 4: Insert leave request
            cur.execute(
                """
                INSERT INTO leave_requests (
                    employee_id,
                    leave_type,
                    start_date,
                    end_date,
                    days,
                    reason,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, 'pending')
                RETURNING request_id
                """,
                (
                    application["employee_id"],
                    leave_type,
                    application["start_date"],
                    application["end_date"],
                    days,
                    application["reason"]
                )
            )

            request_id = cur.fetchone()[0]

            # Step 5: Commit transaction
            conn.commit()

            return {
                "success": True,
                "request_id": request_id,
                "status": "pending",
                "message": "Leave application submitted successfully"
            }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_employee_details(employee_id: str):
    """
    Get employee office and employee type using employee ID.
    """

    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT employee_id, office, employee_type
                FROM employees
                WHERE employee_id = %s
                """,
                (employee_id,)
            )

            employee = cur.fetchone()

            if employee is None:
                return None

            return {
                "employee_id": employee[0],
                "office": employee[1],
                "employee_type": employee[2]
            }

    finally:
        conn.close()


if __name__ == "__main__":

    # Step 1: Prepare leave application
    application = apply_leave.invoke({
        "employee_id": "E1001",
        "leave_type": "casual",
        "start_date": "2027-01-20",
        "end_date": "2027-01-21",
        "reason": "Personal work"
    })

    employee = get_employee_details("E1001")

    print(employee)

    print("\nLeave Application Preview:")
    print(application)

    # Step 2: Confirm application
    if application["success"]:
        result = confirm_leave_application(application)

        print("\nLeave Confirmation Result:")
        print(result)