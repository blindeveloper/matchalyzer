import psycopg2
INVOICES_OUTPUT_FILE = "/opt/airflow/extract-load/data/invoices.csv"
INVOICES_TRANSACTION_FILE = "/opt/airflow/extract-load/data/invoice_transaction_matches.csv"

def connect_to_db():
    print("Connecting to th PostgresSQL database.")
    try:
        conn = psycopg2.connect(
            host="warehouse",
            port=5432,
            dbname="db",
            user="db_user",
            password="db_password"
        )
        return conn
    except psycopg2.Error as e:
        print(f"Database connection failed: {e}")

def create_invoices_table(conn):
    print("Creating invoices table if not exist.")
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE SCHEMA IF NOT EXISTS dev;
            CREATE TABLE IF NOT EXISTS dev.raw_invoices (
                invoice_id UUID PRIMARY KEY,
                company_id UUID,
                company_name TEXT,
                counter_party TEXT,
                created_at TIMESTAMP,
                currency CHAR(3),
                invoice_date DATE,
                invoice_due_date DATE,
                invoice_number TEXT,
                totalAmount NUMERIC(12,2)
            );
        """)
        conn.commit()
        print("Table invoices was created")
    except psycopg2.Error as e:
        print(f"Failed to create table invoices: {e}")
        raise

def create_invoice_transaction_matches(conn):
    print("Creating raw_invoice_transaction_matches table if not exist.")
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE SCHEMA IF NOT EXISTS dev;
            CREATE TABLE IF NOT EXISTS dev.raw_invoice_transaction_matches (
                invoice_id UUID NOT NULL,
                transaction_id UUID NOT NULL,
                expert_type VARCHAR(10),
                expert_email TEXT,
                expert_opinion VARCHAR(10),
                created_at TIMESTAMP,
                PRIMARY KEY (invoice_id, transaction_id, created_at),
                FOREIGN KEY (invoice_id) REFERENCES dev.raw_invoices(invoice_id)
            );
        """)
        conn.commit()
        print("Table invoice_transaction_matches was created")
    except psycopg2.Error as e:
        print(f"Failed to create invoice_transaction_matches table: {e}")
        raise

def insert_invoice_records(conn):
    print("Inserting invoice data into the database")
    
    try:
        cursor = conn.cursor()

        with open(INVOICES_OUTPUT_FILE, "r", encoding="utf-8") as f:
            cursor.copy_expert(
                """
                COPY dev.raw_invoices (
                    company_id,
                    company_name,
                    counter_party,
                    created_at,
                    currency,
                    invoice_date,
                    invoice_due_date,
                    invoice_id,
                    invoice_number,
                    totalAmount
                )
                FROM STDIN
                WITH CSV HEADER;
                """,
                f
            )

        conn.commit()
        cursor.close()
        print("Data successfully inserted")
    except psycopg2.Error as e:
        print(f"Error inserting data into the database {e}")
        raise

def insert_invoice_transaction_matches_records(conn):
    print("Inserting invoice_transaction_matches data into the database")
    
    try:
        cursor = conn.cursor()

        with open(INVOICES_TRANSACTION_FILE, "r", encoding="utf-8") as f:
            cursor.copy_expert(
                """
                COPY dev.raw_invoice_transaction_matches (
                    invoice_id,
                    transaction_id,
                    expert_type,
                    expert_email,
                    expert_opinion,
                    created_at
                )
                FROM STDIN
                WITH CSV HEADER;
                """,
                f
            )

        conn.commit()
        cursor.close()
        print("Data successfully inserted")
    except psycopg2.Error as e:
        print(f"Error inserting data into the database {e}")
        raise

def main():
    try:
        conn = connect_to_db()
        create_invoices_table(conn)
        create_invoice_transaction_matches(conn)
        insert_invoice_records(conn)
        insert_invoice_transaction_matches_records(conn)
    except Exception as e:
        print(f"An error occurred during execution: {e}")
    finally:
        if "conn" in locals():
            conn.close()
            print("Database connection closed.")
