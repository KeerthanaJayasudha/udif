# import os
# import pandas as pd
# import boto3

# from sqlalchemy import create_engine
# from urllib.parse import quote_plus


# def write_dataframe(df, target_dataset):

#     target_type = target_dataset["target_storage_type"]

#     # LOCAL OUTPUT
#     if target_type == "local":

#         output_path = target_dataset["target_location"]

#         os.makedirs(output_path, exist_ok=True)

#         output_file = os.path.join(
#             output_path,
#             "output.json"
#         )

#         df.to_json(
#             output_file,
#             orient="records",
#             indent=2
#         )

#         print(f"\nSaved locally: {output_file}")

#     # S3 OUTPUT
#     elif target_type == "s3":

#         bucket = "universal-file-reader-keerthana"

#         key = "processed/output.json"

#         s3 = boto3.client("s3")

#         json_data = df.to_json(
#             orient="records",
#             indent=2
#         )

#         s3.put_object(
#             Bucket=bucket,
#             Key=key,
#             Body=json_data
#         )

#         print(f"\nUploaded to S3: {key}")

#     # MYSQL OUTPUT
#     elif target_type == "mysql":

#         username = target_dataset["target_username"]

#         password = quote_plus(
#             os.getenv(
#                 target_dataset["target_password_env"]
#             )
#        )

#         host = target_dataset["target_host"]

#         port = target_dataset["target_port"]

#         database = target_dataset["target_database_name"]

#         table = target_dataset.get(
#             "dynamic_table",
#             target_dataset["target_table_name"]
#         )

#         connection_string = (
#             f"mysql+pymysql://"
#             f"{username}:{password}"
#             f"@{host}:{port}/{database}"
#         )

#         engine = create_engine(connection_string)

#         df.to_sql(
#             table,
#             engine,
#             if_exists="append",
#             index=False
#         )

#         print(
#            f"\nWritten to MySQL table: {table}"
#         )

import os
import pandas as pd
import boto3

from sqlalchemy import create_engine
from urllib.parse import quote_plus


def write_dataframe(df, target_dataset):

    target_type = target_dataset["target_storage_type"]

    # LOCAL OUTPUT
    if target_type == "local":

        output_path = target_dataset["target_location"]

        os.makedirs(output_path, exist_ok=True)

        output_file = os.path.join(
            output_path,
            "output.json"
        )

        df.to_json(
            output_file,
            orient="records",
            indent=2
        )

        print(f"\nSaved locally: {output_file}")

    # S3 OUTPUT
    elif target_type == "s3":

        bucket = "universal-file-reader-keerthana"

        key = "processed/output.json"

        s3 = boto3.client("s3")

        json_data = df.to_json(
            orient="records",
            indent=2
        )

        s3.put_object(
            Bucket=bucket,
            Key=key,
            Body=json_data
        )

        print(f"\nUploaded to S3: {key}")

    # MYSQL OUTPUT
    elif target_type == "mysql":

        username = target_dataset["target_username"]

        password = quote_plus(
            target_dataset["target_password_env"]
        )

        host = target_dataset["target_host"]

        port = target_dataset["target_port"]

        database = target_dataset["target_database_name"]

        # ✅ Dynamic table support
        table = target_dataset.get("dynamic_table")

        # ✅ Fallback for DB → DB pipelines
        if not table:

            table = target_dataset.get(
                "target_table_name"
            )

        # ✅ Safety validation
        if not table:

            raise Exception(
                "No target table specified"
            )

        connection_string = (
            f"mysql+pymysql://"
            f"{username}:{password}"
            f"@{host}:{port}/{database}"
        )
        
        engine = create_engine(
            connection_string
        )

        df.to_sql(
            table,
            engine,
            if_exists="replace",
            index=False
        )

        print(
            f"\nWritten to MySQL table: {table}"
        )

    else:

        raise Exception(
            f"Unsupported target type: {target_type}"
        )
    
    