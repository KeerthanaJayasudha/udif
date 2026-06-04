# import os
# import boto3
# import paramiko
# from config.config import Config


# def fetch_input(input_value):

#     source = Config.INPUT["source"]

#     if source == "local":
#         return input_value   # ✅ STRING ONLY

#     elif source == "s3":
#         return fetch_s3(input_value)

#     elif source == "sftp":
#         return fetch_sftp(input_value)

#     else:
#         raise Exception("Unsupported input")


# # ---------------- S3 ----------------
# def fetch_s3(key):

#     s3_cfg = Config.INPUT["s3"]

#     s3 = boto3.client("s3", region_name=s3_cfg["region"])

#     os.makedirs(Config.TEMP_DIR, exist_ok=True)

#     local_path = os.path.join(Config.TEMP_DIR, os.path.basename(key))

#     s3.download_file(s3_cfg["bucket"], key, local_path)

#     return local_path


# # ---------------- SFTP ----------------
# def fetch_sftp(remote_path):

#     sftp_cfg = Config.INPUT["sftp"]

#     transport = paramiko.Transport((sftp_cfg["host"], sftp_cfg["port"]))
#     transport.connect(
#         username=sftp_cfg["user"],
#         password=sftp_cfg["pass"]
#     )

#     sftp = paramiko.SFTPClient.from_transport(transport)

#     os.makedirs(Config.TEMP_DIR, exist_ok=True)

#     local_path = os.path.join(Config.TEMP_DIR, os.path.basename(remote_path))

#     sftp.get(remote_path, local_path)

#     sftp.close()
#     transport.close()

#     return local_path

import os
import boto3
import paramiko

from config.config import Config


def fetch_input(
    input_value,
    source_type
):

    if source_type == "local":

        return input_value

    elif source_type == "s3":

        return fetch_s3(input_value)

    elif source_type == "sftp":

        return fetch_sftp(input_value)

    else:

        raise Exception(
            f"Unsupported source type: {source_type}"
        )


# ---------------- S3 ----------------
def fetch_s3(key):

    s3_cfg = Config.INPUT["s3"]

    s3 = boto3.client(

        "s3",

        region_name=s3_cfg["region"]
    )

    os.makedirs(
        Config.TEMP_DIR,
        exist_ok=True
    )

    local_path = os.path.join(

        Config.TEMP_DIR,

        os.path.basename(key)
    )

    s3.download_file(

        s3_cfg["bucket"],

        key,

        local_path
    )

    return local_path


# ---------------- SFTP ----------------
def fetch_sftp(remote_path):

    sftp_cfg = Config.INPUT["sftp"]

    transport = paramiko.Transport(

        (
            sftp_cfg["host"],
            sftp_cfg["port"]
        )
    )

    transport.connect(

        username=sftp_cfg["user"],

        password=sftp_cfg["pass"]
    )

    sftp = paramiko.SFTPClient.from_transport(
        transport
    )

    os.makedirs(
        Config.TEMP_DIR,
        exist_ok=True
    )

    local_path = os.path.join(

        Config.TEMP_DIR,

        os.path.basename(remote_path)
    )

    sftp.get(
        remote_path,
        local_path
    )

    sftp.close()

    transport.close()

    return local_path
