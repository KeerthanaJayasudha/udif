import os
import json
import boto3

from config.config import Config


def save_output(
    result,
    target_type,
    target_path
):

    # 🔷 Safety checks
    if not isinstance(result, dict):

        print("Invalid result format")

        return

    if (
        "file" not in result
        or "schema" not in result
    ):

        print("Skipping invalid result")

        return

    file_name = (
        os.path.basename(result["file"])
        + ".json"
    )

    # 🔷 LOCAL OUTPUT
    if target_type == "local":

        output_dir = target_path

        os.makedirs(
            output_dir,
            exist_ok=True
        )

        output_path = os.path.join(
            output_dir,
            file_name
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                result,
                f,
                indent=4
            )

        print(f"Saved locally: {output_path}")

    # 🔷 S3 OUTPUT
    elif target_type == "s3":

        s3_cfg = Config.OUTPUT["s3"]

        s3 = boto3.client(

            "s3",

            region_name=s3_cfg["region"]
        )

        bucket = s3_cfg["bucket"]

        key = (
            target_path
            + file_name
        )

        s3.put_object(

            Bucket=bucket,

            Key=key,

            Body=json.dumps(result)
        )

        print(f"Uploaded to S3: {key}")

    else:

        raise Exception(
            f"Invalid target type: {target_type}"
        )
