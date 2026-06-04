import pandas as pd
import os
import sys
import boto3
import paramiko
from utils.db_reader import collect_db_data
from concurrent.futures import ThreadPoolExecutor

from auto_register import auto_register_sources
from utils.source_loader import load_sources_by_pipeline
from config.config import Config
from pipeline.processor import process
from pipeline.dataframe_processor import process_dataframe
from utils.dataframe_writer import write_dataframe


# 🔷 FILTER LOGIC
# def should_process(file):

#     filter_cfg = Config.PROCESSING["filter"]

#     if filter_cfg["type"] == "all":
#         return True

#     elif filter_cfg["type"] == "single":
#         return file == filter_cfg["value"]

#     elif filter_cfg["type"] == "extension":
#         return file.endswith(filter_cfg["value"])

#     return False

# def should_process(file):

#     # Skip generated JSON files
#     if file.endswith(".json"):
#         return False

#     filter_cfg = Config.PROCESSING["filter"]

#     if filter_cfg["type"] == "all":
#         return True

#     elif filter_cfg["type"] == "single":
#         return file == filter_cfg["value"]

#     elif filter_cfg["type"] == "extension":
#         return file.endswith(filter_cfg["value"])

#     return False
def should_process(file):

    print(f"Checking file: {file}")

    # Skip generated JSON files
    if file.endswith(".json"):
        print("Skipped JSON")
        return False

    filter_cfg = Config.PROCESSING["filter"]

    if filter_cfg["type"] == "all":
        print("Accepted")
        return True

    elif filter_cfg["type"] == "single":

        result = file == filter_cfg["value"]

        print(f"Single filter result: {result}")

        return result

    elif filter_cfg["type"] == "extension":

        result = file.endswith(filter_cfg["value"])

        print(f"Extension filter result: {result}")

        return result

    return False

# 🔷 PROCESS SINGLE FILE
def process_single_file(
    file_path,
    source_type,
    target_type,
    target_location
):

    try:

        print(f"Processing file: {file_path}")

        outputs = process(
            file_path,
            source_type,
            target_type,
            target_location,
        )
        print("Parser outputs:", outputs)
        for output in outputs:

            if (
                "status" in output
                and output["status"] == "failed"
            ):
                print(f"Failed: {output['file']}")

        return {
            "file": file_path,
            "success": True
        }

    except Exception as e:

        print(f"Error processing {file_path}: {e}")

        return {
            "file": file_path,
            "success": False,
            "error": str(e)
        }


# 🔷 LOCAL FILE COLLECTION
def collect_local_files(source):

    collected_files = []

    path = source["source_location"]

    recursive = source.get("recursive_scan", True)

    print(f"\nScanning LOCAL source: {path}")

    # ✅ RECURSIVE MODE
    if recursive:

        for root, dirs, files in os.walk(path):

            for file in files:

                if should_process(file):

                    full_path = os.path.join(root, file)

                    collected_files.append({

                        "file_path": full_path,

                        "source_type":
                        source["source_storage_type"],

                        "target_type":
                        source["target_storage_type"],

                        "target_location":
                        source["target_location"]

                    })

    # ✅ NON-RECURSIVE MODE
    else:

        try:

            files = os.listdir(path)

            for file in files:

                full_path = os.path.join(path, file)

                if (
                    os.path.isfile(full_path)
                    and should_process(file)
                ):

                    collected_files.append({

                        "file_path": full_path,

                        "source_type":
                        source["source_storage_type"],

                        "target_type":
                        source["target_storage_type"],

                        "target_location":
                        source["target_location"]

                    })

        except Exception as e:

            print(f"Error scanning {path}: {e}")

    return collected_files


# 🔷 S3 FILE COLLECTION
def collect_s3_files(source):

    collected_files = []

    s3 = boto3.client("s3")

    bucket = Config.INPUT["s3"]["bucket"]

    prefix = source["source_location"]

    print(f"\nScanning S3 source: {prefix}")

    response = s3.list_objects_v2(
        Bucket=bucket,
        Prefix=prefix
    )
    print(response)
    if "Contents" not in response:
        return collected_files

    for obj in response["Contents"]:

        key = obj["Key"]

        if key.endswith("/"):
            continue

        filename = os.path.basename(key)

        if should_process(filename):

            collected_files.append({

                "file_path": key,

                "source_type":
                source["source_storage_type"],

                "target_type":
                source["target_storage_type"],

                "target_location":
                source["target_location"]

            })

    return collected_files


# 🔷 CORE PIPELINE EXECUTION
def run_dynamic_sources(pipeline_id):

    sources = load_sources_by_pipeline(pipeline_id)

    print(
        f"Found {len(sources)} "
        f"source(s) for pipeline {pipeline_id}"
    )

    for source in sources:

        source_type = source["source_storage_type"]

        # 🔹 LOCAL SOURCE
        if source_type == "local":

            files = collect_local_files(source)

            for item in files:

                print(f"\nProcessing file: {item['file_path']}")

                outputs = process(

                    item["file_path"],
                    item["source_type"],
                    item["target_type"],
                    item["target_location"]

                )
                if not outputs:

                    print("No parser output")
                    continue
                parsed_result = outputs[0]
                filename = os.path.basename(
                    item["file_path"]
                )

                # Remove extension
                table_name = os.path.splitext(filename)[0]

                # Convert spaces/hyphens safely
                table_name = (
                    table_name
                    .replace(" ", "_")
                    .replace("-", "_")
                    .lower()
                )

                source["dynamic_table"] = table_name
                # filename = os.path.basename(
                #     item["file_path"]
                # )

                # file_extension = filename.split(".")[-1].lower()

                # # Dynamic MySQL table
                # source["dynamic_table"] = (
                #     f"parsed_{file_extension}"
                # )

                # parsed_result = outputs[0]
                # file_extension = item["file_path"].split(".")[-1]

                # source["dynamic_table"] = (
                #     f"parsed_{file_extension}"
                # )
                # df = pd.DataFrame(
                #     parsed_result["data"]
                # )
                # Skip failed files
                if "data" not in parsed_result:

                    print("\nSkipping failed file")
                    continue

                df = pd.DataFrame(
                    parsed_result["data"]
                )
                processed_df = process_dataframe(df)

                write_dataframe(
                    processed_df,
                    source
                )

            print("\nLocal processing completed")

        # 🔹 S3 SOURCE
        elif source_type == "s3":

            files = collect_s3_files(source)

            for item in files:

                print(f"\nProcessing file: {item['file_path']}")

                outputs = process(

                    item["file_path"],
                    item["source_type"],
                    item["target_type"],
                    item["target_location"]

                )
                if not outputs:

                    print("No parser output")
                    continue
                parsed_result = outputs[0]
                filename = os.path.basename(
                    item["file_path"]
                )

                table_name = os.path.splitext(filename)[0]

                table_name = (
                    table_name
                    .replace(" ", "_")
                    .replace("-", "_")
                    .lower()
                )

                source["dynamic_table"] = table_name
                # filename = os.path.basename(
                #     item["file_path"]
                # )

                # file_extension = filename.split(".")[-1].lower()

                # # Dynamic MySQL table
                # source["dynamic_table"] = (
                #     f"parsed_{file_extension}"
                # )
                # parsed_result = outputs[0]

                # df = pd.DataFrame(
                #     parsed_result["data"]
                # )
                # parsed_result = outputs[0]
                # file_extension = item["file_path"].split(".")[-1]

                # source["dynamic_table"] = (
                #     f"parsed_{file_extension}"
                # )

                # Skip failed files
                if "data" not in parsed_result:

                    print("\nSkipping failed file")
                    continue

                df = pd.DataFrame(
                    parsed_result["data"]
                )

                processed_df = process_dataframe(df)

                write_dataframe(
                    processed_df,
                    source
                )

            print("\nS3 processing completed")

        # 🔹 DATABASE SOURCE
        elif source_type in ["postgres", "mysql"]:

            data = collect_db_data(source)

            processed_df = process_dataframe(data)
            source.pop("dynamic_table", None)
            write_dataframe(
                processed_df,
                source
            )

            print("\nDatabase processing completed")

        else:

            print(
                f"\nUnsupported source type: {source_type}"
            )


# 🔷 MAIN RUNNER
def run():

    if len(sys.argv) < 2:

        print("❌ Please provide pipeline_id")

        print("👉 Example: python main.py 1")

        return

    pipeline_id = int(sys.argv[1])

    print(f"🚀 Running pipeline: {pipeline_id}")

    run_dynamic_sources(pipeline_id)


# 🔷 ENTRY POINT
if __name__ == "__main__":

    # auto_register_sources()

    run()


