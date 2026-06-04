# import os

# from utils.source_registry import register_source


# ROOT = r"C:/SOURCE_REGISTRY"


# for folder in os.listdir(ROOT):

#     full_path = os.path.join(ROOT, folder)

#     if os.path.isdir(full_path):

#         register_source(full_path)

# import os

# from utils.source_registry import register_source


# ROOT = r"C:\SOURCE_REGISTRY"


# print(f"Scanning registry root: {ROOT}")


# if not os.path.exists(ROOT):

#     print("ROOT folder does not exist")

# else:

#     folders = os.listdir(ROOT)

#     print(f"Found folders: {folders}")

#     for folder in folders:

#         full_path = os.path.join(ROOT, folder)

#         if os.path.isdir(full_path):

#             print(f"Registering source: {full_path}")

#             register_source(full_path)

import os

from utils.source_registry import register_source


ROOT = r"C:\SOURCE_REGISTRY"


def auto_register_sources():

    print(f"Scanning registry root: {ROOT}")

    if not os.path.exists(ROOT):

        print("ROOT folder does not exist")

        return

    folders = os.listdir(ROOT)

    for folder in folders:

        full_path = os.path.join(ROOT, folder)

        if os.path.isdir(full_path):

            register_source(full_path)


if __name__ == "__main__":

    auto_register_sources()
