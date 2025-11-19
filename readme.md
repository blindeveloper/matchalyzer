### Project structure
- `airflow/`: Airflow configuration and plugins.
- `dbt/`: DBT project files for data transformations.
- `extract-load/`: Python scripts for data extraction and loading.
- `postgres/`: Postgres initialization scripts.
- `docker-compose.yml`: Docker Compose configuration file.

### Requirements
- **Docker**: Make sure Docker Desktop (Mac/Windows/Linux) is installed.
- **Docker Compose**: Usually comes with Docker Desktop.

Check installation:

```bash
docker --version
docker compose version
```

### Setup:
1.	Run `docker compose up` from the root directory. This will start all services (Airflow, Postgres, DBT).
2.	Wait until all services are fully up. Monitor logs in the terminal.
3.	Access Airflow UI at `http://localhost:8000`.
4.	For Airflow 3.x standalone, the admin password is generated automatically.
    - Search for password in the logs and copy it.
    - Username is admin.
5.	Trigger DAG api-dbt-orchestrator_v9 manually.
6.	The DAG runs 3 tasks in order:
    - extract_data_task – calls API and saves data to .csv file.
    - load_data_task – loads data from .csv files into Postgres.
    - transform_data_task – runs DBT transformations.
7.	Monitor task progress in the Airflow UI.
8.	Connect to Postgres (example credentials):
    - Host: localhost
    - Port: 6000
    - Database: db
    - User: db_user
    - Password: db_password
9.	Verify data has been loaded and transformed correctly.
10.	Tables raw, stg, and mart should be created under schema dev.
11.	All final transformed data is in the mart tables, each corresponding to a question from the task description.
12.	Stop services when done with `docker compose down`.