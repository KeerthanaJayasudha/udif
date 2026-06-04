# from parsers.csv_parser import parse_csv
# from parsers.txt_parser import parse_txt
# from parsers.xml_parser import parse_xml
# from parsers.pdf_parser import parse_pdf
# from parsers.png_parser import parse_png
# from parsers.docx_parser import parse_docx

# def get_parser(file_type):
#     parsers = {
#         "csv": parse_csv,
#         "txt": parse_txt,
#         "xml": parse_xml,
#         "pdf": parse_pdf,
#         "png": parse_png,
#         "docx": parse_docx
#     }

#     if file_type not in parsers:
#         raise Exception(f"No parser for type: {file_type}")

#     return parsers[file_type]

import importlib
from config.config import Config


def get_parser(file_type):

    parsers = Config.PARSERS

    if file_type not in parsers:
        raise Exception(f"No parser configured for type: {file_type}")

    parser_path = parsers[file_type]

    # Split module + function
    module_path, function_name = parser_path.rsplit(".", 1)

    # Import module dynamically
    module = importlib.import_module(module_path)

    # Get function dynamically
    parser_function = getattr(module, function_name)

    return parser_function

