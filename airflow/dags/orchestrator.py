import sys
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from airflow.providers.docker.operators.docker import DockerOperator
from docker.types import Mount
from pathlib import Path
import os

HOST_PROJECT_DIR = Path(os.environ["HOST_PROJECT_ROOT"])
DBT_PROJECT_DIR = HOST_PROJECT_DIR / "dbt" / "dbt_project"
DBT_PROFILES_DIR = HOST_PROJECT_DIR / "dbt" / "profiles.yml"
PROJECT_NAME = HOST_PROJECT_DIR.name
NETWORK_NAME = f"{PROJECT_NAME}_my-network"

# extending Python’s module search path
sys.path.append("/opt/airflow/extract-load")
from extract_records import main as extract_records
from load_records import main as load_records

default_args = {
    "description": "A DAG to orchestrate data",
    "start_date": datetime(2025,11,19)
}

dag = DAG(
    dag_id = "api-dbt-orchestrator_v9",
    default_args = default_args,
    schedule=None,
    catchup=False
)

with dag:
    task1 = PythonOperator(
        task_id="extract_data_task",
        python_callable=extract_records
    )
    task2 = PythonOperator(
        task_id="load_data_task",
        python_callable=load_records
    )
    task3 = DockerOperator(
        task_id="transform_data_task",
        image="ghcr.io/dbt-labs/dbt-postgres:1.9.latest",
        command="run",
        working_dir="/usr/app",
        mounts=[
            Mount(
                source=str(DBT_PROJECT_DIR),
                target="/usr/app",
                type="bind"
            ),
            Mount(
                source=str(DBT_PROFILES_DIR),
                target="/root/.dbt/profiles.yml",
                type="bind"
            ),
        ],
        network_mode=str(NETWORK_NAME),
        docker_url="unix://var/run/docker.sock",
        auto_remove="success"
    )

    task1 >> task2 >> task3