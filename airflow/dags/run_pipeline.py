
from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

with DAG(
    dag_id="universal_file_reader_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule="@hourly",
    catchup=False
) as dag:

    run_pipeline = BashOperator(
        task_id="run_main_py",
        bash_command="cd /opt/project && python main.py 5"
    )


    