import pandas as pd
import psycopg2
from sqlalchemy import create_engine, text
import os
from tqdm import tqdm
import argparse


def create_connection(db_config):
    """Create PostgreSQL connection"""
    try:
        conn_string = f"postgresql://{db_config['user']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['database']}"
        engine = create_engine(conn_string)
        return engine
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return None


def run_schema(engine, schema_file_path):
    """Run the schema SQL file to drop and recreate all tables"""
    print(f"Running schema from {schema_file_path}...")

    if not os.path.exists(schema_file_path):
        print(f"✗ Schema file not found: {schema_file_path}")
        return False

    try:
        with open(schema_file_path, 'r') as f:
            schema_sql = f.read()

        with engine.connect() as conn:
            # Execute the entire schema
            conn.execute(text(schema_sql))
            conn.commit()

        print("✓ Schema executed successfully - all tables recreated")
        return True

    except Exception as e:
        print(f"✗ Error running schema: {e}")
        return False


def import_data_to_postgres(
        scaled_data_dir="/home/michalis/Documents/UofT/MSRG/CloudDB_discussion/benchmarks/Job_extended/data/scaled",
        original_data_dir="/home/michalis/Documents/UofT/MSRG/CloudDB_discussion/benchmarks/Job/data",
        schema_file=None,
        db_config=None,
        use_fast_copy=True,
        temp_dir="/tmp/cleaned_csvs"
):
    """
    Import data using pandas for cleaning + fast PostgreSQL COPY

    Two-step process:
    1. Clean malformed CSVs with pandas (saves to temp directory)
    2. Use fast COPY command on cleaned files
    """

    # Default database config
    if db_config is None:
        db_config = {
            'host': 'localhost',
            'database': 'postgres_brad',
            'user': 'postgres',  # Change this
            'password': '',  # Change this
            'port': 5432
        }

    # CSV reading parameters (same as your JSON config)
    csv_kwargs = {
        "sep": ",",
        "header": 0,
        "escapechar": "\\",
        "encoding": "utf-8",
        "quotechar": "\"",
        "on_bad_lines": "skip",  # This handles malformed lines!
        "doublequote": True
    }

    # Define your tables and their file locations
    table_files = [
        # Scaled tables
        ("aka_name", f"{scaled_data_dir}/aka_name.csv"),
        ("cast_info", f"{scaled_data_dir}/cast_info.csv"),
        ("company_name", f"{scaled_data_dir}/company_name.csv"),
        ("movie_companies", f"{scaled_data_dir}/movie_companies.csv"),
        ("movie_info_idx", f"{scaled_data_dir}/movie_info_idx.csv"),
        ("person_info", f"{scaled_data_dir}/person_info.csv"),
        ("char_name", f"{scaled_data_dir}/char_name.csv"),
        ("movie_info", f"{scaled_data_dir}/movie_info.csv"),
        ("movie_keyword", f"{scaled_data_dir}/movie_keyword.csv"),
        ("name", f"{scaled_data_dir}/name.csv"),
        ("title", f"{scaled_data_dir}/title.csv"),

        # Original tables (not scaled)
        ("comp_cast_type", f"{original_data_dir}/comp_cast_type.csv"),
        ("info_type", f"{original_data_dir}/info_type.csv"),
        ("kind_type", f"{original_data_dir}/kind_type.csv"),
        ("movie_link", f"{original_data_dir}/movie_link.csv"),
        ("aka_title", f"{original_data_dir}/aka_title.csv"),
        ("company_type", f"{original_data_dir}/company_type.csv"),
        ("complete_cast", f"{original_data_dir}/complete_cast.csv"),
        ("keyword", f"{original_data_dir}/keyword.csv"),
        ("link_type", f"{original_data_dir}/link_type.csv"),
        ("role_type", f"{original_data_dir}/role_type.csv"),
    ]

    # Create temp directory for cleaned CSVs
    os.makedirs(temp_dir, exist_ok=True)

    # Connect to database
    engine = create_connection(db_config)
    if not engine:
        return False

    # Run schema to recreate tables if provided
    if schema_file:
        if not run_schema(engine, schema_file):
            return False

    if use_fast_copy:
        return import_with_copy_after_cleaning(table_files, csv_kwargs, temp_dir, db_config)
    else:
        return import_with_pandas_only(table_files, csv_kwargs, engine)


def import_with_copy_after_cleaning(table_files, csv_kwargs, temp_dir, db_config):
    """Step 1: Clean CSVs with pandas, Step 2: Fast COPY"""

    print("Phase 1: Cleaning CSVs with pandas...")
    cleaned_files = []

    # Clean all CSVs first
    for table_name, csv_path in tqdm(table_files, desc="Cleaning CSVs"):
        if not os.path.exists(csv_path):
            print(f"✗ File not found: {csv_path}")
            continue

        try:
            # Read with pandas (handles malformed lines)
            df = pd.read_csv(csv_path, **csv_kwargs)

            if len(df) == 0:
                print(f"⚠ {table_name} is empty")
                continue

            # Clean the dataframe
            df = clean_dataframe(df, table_name)

            # Save cleaned CSV
            cleaned_path = os.path.join(temp_dir, f"{table_name}_cleaned.csv")
            df.to_csv(
                cleaned_path,
                index=False,
                escapechar='\\',
                quoting=1,  # Quote all non-numeric fields
                na_rep='',  # Empty string for NULL
                encoding='utf-8'
            )

            cleaned_files.append((table_name, cleaned_path, len(df)))
            print(f"✓ Cleaned {table_name}: {len(df)} rows")

        except Exception as e:
            print(f"✗ Error cleaning {table_name}: {e}")
            continue

    print(f"\nPhase 2: Fast COPY loading {len(cleaned_files)} tables...")

    # Connect with psycopg2 for COPY
    conn = psycopg2.connect(
        host=db_config['host'],
        database=db_config['database'],
        user=db_config['user'],
        password=db_config['password'],
        port=db_config['port']
    )
    cur = conn.cursor()

    success_count = 0
    total_rows = 0

    for table_name, cleaned_path, row_count in tqdm(cleaned_files, desc="COPY loading"):
        try:
            with open(cleaned_path, 'r', encoding='utf-8') as f:
                cur.copy_expert(
                    f"COPY {table_name} FROM STDIN WITH "
                    f"DELIMITER ',' CSV HEADER NULL ''",
                    f
                )

            print(f"✓ Loaded {row_count} rows into {table_name}")
            success_count += 1
            total_rows += row_count

        except Exception as e:
            print(f"✗ Error loading {table_name}: {e}")
            conn.rollback()
            continue

    conn.commit()
    cur.close()
    conn.close()

    print(f"\nImport complete! {success_count}/{len(cleaned_files)} tables, {total_rows:,} total rows")
    return True


def import_with_pandas_only(table_files, csv_kwargs, engine):
    """Fallback: Use pandas to_sql (slower but reliable)"""

    success_count = 0

    print(f"Importing {len(table_files)} tables with pandas...")

    for table_name, csv_path in tqdm(table_files, desc="Importing tables"):

        if not os.path.exists(csv_path):
            print(f"✗ File not found: {csv_path}")
            continue

        try:
            # Read CSV with pandas (handles malformed lines automatically)
            df = pd.read_csv(csv_path, **csv_kwargs)

            if len(df) == 0:
                print(f"⚠ {table_name} is empty")
                continue

            # Clean the dataframe
            df = clean_dataframe(df, table_name)

            # Insert into database using pandas
            df.to_sql(
                table_name,
                engine,
                if_exists='append',
                index=False,
                method='multi',
                chunksize=10000
            )

            print(f"✓ Imported {len(df)} rows into {table_name}")
            success_count += 1

        except Exception as e:
            print(f"✗ Error importing {table_name}: {e}")
            continue

    print(f"\nImport complete! {success_count}/{len(table_files)} tables imported successfully.")
    return True


def clean_dataframe(df, table_name):
    """
    Minimal generic cleaning - let 'on_bad_lines' do the heavy lifting
    """
    # Remove completely empty rows
    df = df.dropna(how='all')

    # Generic cleaning for all tables
    for col in df.columns:
        if df[col].dtype == 'object':
            # Replace pandas 'nan' strings with actual None for SQL NULL
            df[col] = df[col].replace('nan', None)
            df[col] = df[col].replace('', None)
            # Keep as object type - let PostgreSQL handle conversion

    return df


def test_csv_reading(csv_path):
    """
    Test reading a problematic CSV file
    """
    csv_kwargs = {
        "sep": ",",
        "header": 0,
        "escapechar": "\\",
        "encoding": "utf-8",
        "quotechar": "\"",
        "on_bad_lines": "skip",
        "doublequote": True
    }

    try:
        df = pd.read_csv(csv_path, **csv_kwargs)
        print(f"✓ Successfully read {len(df)} rows from {csv_path}")
        return True
    except Exception as e:
        print(f"✗ Error reading {csv_path}: {e}")
        return False


def main():
    """Main function with command line arguments"""
    parser = argparse.ArgumentParser(description='Import IMDB data to PostgreSQL using pandas')

    parser.add_argument('--scaled-dir',
                        default='/home/michalis/Documents/UofT/MSRG/CloudDB_discussion/benchmarks/Job_extended/data/scaled',
                        help='Directory containing scaled CSV files')

    parser.add_argument('--original-dir',
                        default='/home/michalis/Documents/UofT/MSRG/CloudDB_discussion/benchmarks/Job/data',
                        help='Directory containing original CSV files')

    parser.add_argument('--schema',
                        help='Path to schema SQL file (will drop and recreate all tables)')

    parser.add_argument('--test-csv',
                        help='Test reading a specific CSV file')

    parser.add_argument('--host', default='localhost',
                        help='Database host')

    parser.add_argument('--database', default='postgres_brad',
                        help='Database name')

    parser.add_argument('--user', default='postgres',
                        help='Database user')

    parser.add_argument('--password', default='',
                        help='Database password')

    parser.add_argument('--port', type=int, default=5432,
                        help='Database port')

    parser.add_argument('--fast', action='store_true', default=True,
                        help='Use fast COPY after pandas cleaning (default)')

    parser.add_argument('--slow', action='store_true',
                        help='Use slower pandas to_sql method')

    parser.add_argument('--temp-dir', default='/tmp/cleaned_csvs',
                        help='Directory for cleaned CSV files')

    args = parser.parse_args()

    # Test CSV reading if requested
    if args.test_csv:
        test_csv_reading(args.test_csv)
        return

    # Database configuration
    db_config = {
        'host': args.host,
        'database': args.database,
        'user': args.user,
        'password': args.password,
        'port': args.port
    }

    # Run the import
    success = import_data_to_postgres(
        scaled_data_dir=args.scaled_dir,
        original_data_dir=args.original_dir,
        schema_file=args.schema,
        db_config=db_config,
        use_fast_copy=not args.slow,
        temp_dir=args.temp_dir
    )

    if success:
        print("✓ Data import completed successfully!")
    else:
        print("✗ Data import failed!")


if __name__ == "__main__":
    main()