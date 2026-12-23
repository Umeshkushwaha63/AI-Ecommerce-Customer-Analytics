
from dashboard.database import run_query


def execute_sql(sql_query):
    """
    Executes SQL queries using the centralized
    PostgreSQL database connection.
    """
    try:
        return run_query(sql_query)

    except Exception as e:
        print("SQL EXECUTION ERROR:", repr(e), flush=True)
        return None
