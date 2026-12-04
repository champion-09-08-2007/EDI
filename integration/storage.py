import sqlite3

from config import DATABASE_PATH, OUTPUT_DIR


def get_connection():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DATABASE_PATH)


def save_conjunction_table(connection, table):
    table.to_sql("collision_screening", connection, if_exists="replace", index=False)


def save_koi_table(connection, table):
    table.to_sql("exoplanet_koi_reference", connection, if_exists="replace", index=False)
