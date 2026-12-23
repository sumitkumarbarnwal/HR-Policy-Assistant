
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
                "casual": employee[1],
                "sick": employee[2],
                "earned": employee[3],
                "optional_holidays": employee[4]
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


if __name__ == "__main__":

    result = get_leave_balance.invoke({
        "employee_id": "E1001",
        "leave_type": "all"
    })

    print(result)