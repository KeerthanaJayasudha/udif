import mysql.connector


def get_connection():

    connection = mysql.connector.connect(
        host="host.docker.internal",
        user="root",
        password="Keerthi@1911",
        database="ufr_metadata"
)
    return connection
