from utils.db import get_connection


def load_sources_by_pipeline(pipeline_id):

    query = """
    SELECT

        src.dataset_id AS source_dataset_id,
        src.dataset_name AS source_dataset_name,
        src.dataset_type AS source_dataset_type,
        src.storage_type AS source_storage_type,
        src.location AS source_location,
        src.recursive_scan,

        src.host,
        src.port,
        src.username,
        src.password_env,
        src.database_name,
        src.table_name,

        tgt.dataset_id AS target_dataset_id,
        tgt.dataset_name AS target_dataset_name,
        tgt.storage_type AS target_storage_type,
        tgt.location AS target_location,

        tgt.host AS target_host,
        tgt.port AS target_port,
        tgt.username AS target_username,
        tgt.password_env AS target_password_env,
        tgt.database_name AS target_database_name,
        tgt.table_name AS target_table_name

    FROM pipeline_config pc

    JOIN datasets src
        ON src.dataset_id = pc.source_dataset_id

    JOIN datasets tgt
        ON tgt.dataset_id = pc.target_dataset_id

    WHERE pc.pipeline_id = %s
    """

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute(query, (pipeline_id,))

    results = cursor.fetchall()

    cursor.close()
    connection.close()

    # 🔴 DEBUG PRINT
    print(
        f"\nLoaded {len(results)} "
        f"dataset(s) from DB for pipeline {pipeline_id}"
    )

    # 🔴 VALIDATION
    for source in results:

        # target storage type required
        if not source.get("target_storage_type"):

            raise Exception(
                "Missing target_storage_type"
            )

        # LOCAL / S3 TARGETS
        if source["target_storage_type"] in ["local", "s3"]:

            if not source.get("target_location"):

                raise Exception(
                    "Missing target_location"
                )

        # MYSQL / POSTGRES TARGETS
        elif source["target_storage_type"] in ["mysql", "postgres"]:

            required_fields = [

                "target_host",
                "target_port",
                "target_database_name"

            ]

            for field in required_fields:

                if not source.get(field):

                    raise Exception(
                        f"Missing {field} for DB target"
                    )

    return results
