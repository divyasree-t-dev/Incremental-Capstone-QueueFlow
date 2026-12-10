import configparser
from pathlib import Path

import pyodbc


CONFIG_PATH = (
    Path(__file__).resolve().parents[1]
    / "config"
    / "database.properties"
)


def get_connection():
    config = configparser.ConfigParser()

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Database configuration not found: {CONFIG_PATH}"
        )

    config.read(CONFIG_PATH)

    db = config["database"]

    connection_string = (
        f"DRIVER={{{db['driver']}}};"
        f"SERVER={db['server']};"
        f"DATABASE={db['database']};"
        f"Trusted_Connection={db['trusted_connection']};"
        f"TrustServerCertificate={db['trust_server_certificate']};"
    )

    return pyodbc.connect(connection_string, timeout=5)