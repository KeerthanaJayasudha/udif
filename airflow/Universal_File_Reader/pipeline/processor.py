# import os
# import shutil
# from ingestion.input_handler import fetch_input
# from storage.output_handler import save_output
# from parsers.parser_factory import get_parser
# from config.config import Config


# def process(input_value):
#     try:
#         file_path = fetch_input(input_value)

#         file_type = file_path.split(".")[-1].lower()

#         # if file_type not in Config.PROCESSING["supported_types"]:
#         if file_type not in Config.PARSERS:

#             raise Exception(f"Unsupported file type: {file_type}")

#         parser = get_parser(file_type)

#         result = parser(file_path)

#         # ✅ ONLY SAVE IF SUCCESS
#         if "schema" in result:
#             save_output(result)

#         return [result]

#     except Exception as e:
#         print(f"ERROR processing {input_value}: {e}")

#         # Handle failed files — copy to failed dir, keep original intact
#         if file_path.startswith(Config.TEMP_DIR):
#             os.remove(file_path)
#         else:
#             failed_dir = "data/failed"
#             os.makedirs(failed_dir, exist_ok=True)
#             shutil.copy2(file_path, os.path.join(failed_dir, os.path.basename(file_path)))

#         return [{ 
#             "file": input_value,
#             "status": "failed",
#             "error": str(e)
#         }]

# import os
# import shutil

# from ingestion.input_handler import fetch_input
# from storage.output_handler import save_output
# from parsers.parser_factory import get_parser
# from config.config import Config


# def process(input_value, target_type, target_path):


#     file_path = None

#     try:
#         file_path = fetch_input(input_value)

#         file_type = file_path.split(".")[-1].lower()

#         # Check whether parser exists for file type
#         if file_type not in Config.PARSERS:
#             raise Exception(f"Unsupported file type: {file_type}")

#         # Get parser dynamically
#         parser = get_parser(file_type)

#         # Parse file
#         result = parser(file_path)

#         # Save output only if parsing successful
#         if "schema" in result:
#             # save_output(result)
#             save_output(result, target_type, target_path)


#         return [result]

#     except Exception as e:

#         print(f"ERROR processing {input_value}: {e}")

#         # Handle failed files
#         if file_path:

#             # If temporary downloaded file (S3/SFTP)
#             if file_path.startswith(Config.TEMP_DIR):

#                 # remove temp file only
#                 if os.path.exists(file_path):
#                     os.remove(file_path)

#             else:

#                 # Keep original file intact
#                 # Copy failed file into failed folder

#                 failed_dir = "data/failed"

#                 os.makedirs(failed_dir, exist_ok=True)

#                 failed_path = os.path.join(
#                     failed_dir,
#                     os.path.basename(file_path)
#                 )

#                 shutil.copy2(file_path, failed_path)

#                 print(f"Copied failed file to: {failed_path}")

#         return [{
#             "file": input_value,
#             "status": "failed",
#             "error": str(e)
#         }]

import os
import shutil

from ingestion.input_handler import fetch_input
from storage.output_handler import save_output
from parsers.parser_factory import get_parser
from config.config import Config


def process(
    input_value,
    source_type,
    target_type,
    target_path
):

    file_path = None

    try:

        # 🔷 Fetch input dynamically
        file_path = fetch_input(
            input_value,
            source_type
        )

        file_type = file_path.split(".")[-1].lower()

        # 🔷 Check parser support
        if file_type not in Config.PARSERS:

            raise Exception(
                f"Unsupported file type: {file_type}"
            )

        # 🔷 Get parser
        parser = get_parser(file_type)

        # 🔷 Parse file
        result = parser(file_path)

        # 🔷 Save only for file-based targets
        if target_type in ["local", "s3"]:

            if "schema" in result:

                save_output(
                    result,
                    target_type,
                    target_path
                )

        return [result]

    except Exception as e:

        print(
            f"ERROR processing "
            f"{input_value}: {e}"
        )

        # 🔷 Handle failed files
        if file_path:

            # temp downloaded file
            if file_path.startswith(
                Config.TEMP_DIR
            ):

                if os.path.exists(file_path):

                    os.remove(file_path)

            else:

                failed_dir = "data/failed"

                os.makedirs(
                    failed_dir,
                    exist_ok=True
                )

                failed_path = os.path.join(

                    failed_dir,

                    os.path.basename(file_path)
                )

                shutil.copy2(
                    file_path,
                    failed_path
                )

                print(
                    f"Copied failed file to: "
                    f"{failed_path}"
                )

        return [{

            "file": input_value,

            "status": "failed",

            "error": str(e)

        }]
    
    




