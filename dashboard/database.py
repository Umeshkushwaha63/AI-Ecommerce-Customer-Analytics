import os

import pandas as pd
import psycopg2
import streamlit as st
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)


# ============================================================
# LOAD .ENV
# ============================================================

load_dotenv(
    os.path.join(PROJECT_ROOT, ".env")
)


# ============================================================
# GET SECRET
# ============================================================

def get_secret(key):
    """
    Get configuration in this order:

    1. Environment variables / .env
    2. Streamlit Cloud Secrets

    Returns None if the value is not found.
    """

    value = os.getenv(key)

    if value:
        return value

    try:
        value = st.secrets.get(key)

        if value:
            return value

    except Exception:
        pass

    return None


# ============================================================
# STREAMLIT CLOUD / SUPABASE CONFIGURATION
# ============================================================

DB_HOST = get_secret("DB_HOST")
DB_PORT = get_secret("DB_PORT")
DB_USER = get_secret("DB_USER")
DB_PASSWORD = get_secret("DB_PASSWORD")
DB_NAME = get_secret("DB_NAME")


# ============================================================
# LOCAL POSTGRESQL CONFIGURATION
# ============================================================
# DUMMY LOCAL PASSWORD
# Replace this with your actual local PostgreSQL password.
# ============================================================

LOCAL_DB_CONFIG = {
    "host": "localhost",
    "database": "ai_ecommerce_analytics",
    "user": "postgres",
    "password": "you.mezh63@",
    "port": "5432",
}


# ============================================================
# DATABASE CONNECTION
# ============================================================


def get_connection():

    # Check Supabase credentials first
    config = {
        "host": DB_HOST,
        "port": DB_PORT,
        "user": DB_USER,
        "password": DB_PASSWORD,
        "dbname": DB_NAME
    }

    # Use Supabase when all credentials are available
    if all(config.values()):
        return psycopg2.connect(
            **config,
            sslmode="require",
            connect_timeout=15
        )

    # Do not silently fall back to localhost in deployment
    if os.getenv("STREAMLIT_RUNTIME_ENV") == "cloud":
        raise RuntimeError(
            "Supabase credentials are missing. "
            "Check Streamlit Cloud Secrets."
        )

    # Local PostgreSQL fallback
    return psycopg2.connect(
        host=LOCAL_DB_CONFIG["host"],
        database=LOCAL_DB_CONFIG["database"],
        user=LOCAL_DB_CONFIG["user"],
        password=LOCAL_DB_CONFIG["password"],
        port=LOCAL_DB_CONFIG["port"],
        connect_timeout=15
    )


    # --------------------------------------------------------
    # LOCAL POSTGRESQL
    # --------------------------------------------------------

    return psycopg2.connect(
        host=LOCAL_DB_CONFIG["host"],
        database=LOCAL_DB_CONFIG["database"],
        user=LOCAL_DB_CONFIG["user"],
        password=LOCAL_DB_CONFIG["password"],
        port=LOCAL_DB_CONFIG["port"],
        connect_timeout=15
    )


# ============================================================
# RUN SELECT QUERY
# ============================================================

def run_query(query, params=None):
    conn = None

    try:
        conn = get_connection()

        df = pd.read_sql_query(
            query,
            conn,
            params=params
        )

        return df

    except Exception as e:
        st.error(f"Database Error: {e}")
        return None

    finally:
        if conn:
            conn.close()


# ============================================================
# EXECUTE QUERY
# ============================================================

def execute_query(query, params=None):

    conn = get_connection()

    cur = conn.cursor(
        cursor_factory=RealDictCursor
    )

    try:

        cur.execute(
            query,
            params
        )

        conn.commit()

        # SELECT queries return rows
        try:

            rows = cur.fetchall()

            return pd.DataFrame(rows)

        except psycopg2.ProgrammingError:

            # INSERT / UPDATE / DELETE etc.
            return pd.DataFrame()

    except Exception:

        conn.rollback()

        raise

    finally:

        cur.close()
        conn.close()


# ============================================================
# TEST CONNECTION
# ============================================================

def test_connection():
    try:
        conn = get_connection()
        conn.close()
        return True

    except Exception as e:
        st.error(f"Database connection failed: {e}")
        print("DATABASE CONNECTION ERROR:", repr(e), flush=True)
        return False