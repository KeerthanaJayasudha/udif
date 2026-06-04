import os
import pandas as pd

from urllib.parse import quote_plus
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()


def collect_db_data(source):

    username = source["username"]

    password = os.getenv(source["password_env"])

    host = source["host"]

    port = source["port"]

    database = source["database_name"]

    table = source["table_name"]

    storage_type = source["source_storage_type"]

    query = f"SELECT * FROM {table}"
    password = os.getenv(source["password_env"])

    if not password:

        raise Exception(
            f"Environment variable not found: "
            f"{source['password_env']}"
        )

    # Encode special characters in password
    password = quote_plus(password)

    # MYSQL
    if storage_type == "mysql":

        connection_string = (
            f"mysql+pymysql://{username}:{password}"
            f"@{host}:{port}/{database}"
        )

    # POSTGRES
    elif storage_type == "postgres":

        connection_string = (
            f"postgresql://{username}:{password}"
            f"@{host}:{port}/{database}"
        )

    else:

        raise Exception(
            f"Unsupported DB type: {storage_type}"
        )

    engine = create_engine(connection_string)

    df = pd.read_sql(query, engine)

    print(
        f"Loaded {len(df)} rows "
        f"from {storage_type} table {table}"
    )

    return df
