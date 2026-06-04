# import os

# from utils.db import get_connection


# def register_source(path):

#     connection = get_connection()

#     cursor = connection.cursor()

#     source_name = os.path.basename(path)

#     # check if already exists
#     check_query = """
#         SELECT id
#         FROM ingestion_sources
#         WHERE path = %s
#     """

#     cursor.execute(check_query, (path,))

#     existing = cursor.fetchone()

#     if existing:
#         print(f"Source already exists: {path}")

#     else:

#         insert_query = """
#             INSERT INTO ingestion_sources
#             (
#                 source_name,
#                 source_type,
#                 path,
#                 active,
#                 recursive_scan
#             )

#             VALUES (%s, %s, %s, %s, %s)
#         """

#         values = (
#             source_name,
#             "local",
#             path,
#             True,
#             True
#         )

#         cursor.execute(insert_query, values)

#         connection.commit()

#         print(f"Registered new source: {path}")

#     cursor.close()
#     connection.close()

import os

from utils.db import get_connection


def register_source(path):

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    check_query = """
        SELECT *
        FROM ingestion_sources
        WHERE path = %s
    """

    cursor.execute(check_query, (path,))

    existing = cursor.fetchone()

    if existing:

        print(f"Source already registered: {path}")

    else:

        source_name = os.path.basename(path)

        insert_query = """
            INSERT INTO ingestion_sources
            (
                source_name,
                source_type,
                path,
                active,
                recursive_scan
            )

            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            source_name,
            "local",
            path,
            True,
            True
        )

        cursor.execute(insert_query, values)

        connection.commit()

        print(f"Registered new source: {path}")

    cursor.close()

    connection.close()
