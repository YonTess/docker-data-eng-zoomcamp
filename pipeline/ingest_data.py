#!/usr/bin/env python
# coding: utf-8
"""
NYC Yellow Taxi data ingestion script.

Reads NYC yellow-taxi trip data from a remote CSV source and loads it into
PostgreSQL in configurable chunks to manage memory usage. The first chunk
creates or replaces the destination table; subsequent chunks are appended.

Configuration:
  - Database: PostgreSQL at localhost:5432 (credentials configurable via CLI)
  - Database name: ny_taxi
  - Table name: yellow_taxi_data
  - Data source: NYC TLC GitHub releases (gzip-compressed CSV)
  - Chunk size: 100,000 rows per batch
  - Default month: January 2021
"""

import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

# Column data types for the yellow taxi data, using nullable integer types (Int64)
# and nullable string type (string) where appropriate
dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64"
}

# Columns to parse as datetime objects during CSV import
parse_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]


@click.command()
@click.option('--pg-user', default='root', help='PostgreSQL username')
@click.option('--pg-pass', default='root', help='PostgreSQL password')
@click.option('--pg-host', default='localhost', help='PostgreSQL host')
@click.option('--pg-port', default='5432', help='PostgreSQL port')
@click.option('--pg-db', default='ny_taxi', help='PostgreSQL database name')
@click.option('--year', default=2021, type=int, help='Year of data to download')
@click.option('--month', default=1, type=int, help='Month of data to download')
@click.option('--target-table', default='yellow_taxi_data', help='Target table name in PostgreSQL')
@click.option('--chunksize', default=100000, type=int, help='Number of rows per chunk')
def run(pg_user, pg_pass, pg_host, pg_port, pg_db, year, month, target_table, chunksize):
    """
    Download and ingest NYC yellow taxi data into PostgreSQL.

    Reads the specified CSV file from NYC TLC GitHub releases in chunks,
    creates the destination table on the first chunk, and appends all
    subsequent chunks. Progress is displayed using tqdm.
    """
    click.echo(f"Ingesting NYC Yellow Taxi data ({year}-{month:02d}) into {pg_db}.{target_table}")
    click.echo(f"Database: {pg_host}:{pg_port}, Chunk size: {chunksize}")

    # Construct the download URL for the gzip-compressed CSV
    prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow'
    url = f'{prefix}/yellow_tripdata_{year}-{month:02d}.csv.gz'

    # Create SQLAlchemy engine for PostgreSQL connection
    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')

    # Read the CSV in chunks with specified dtypes and date parsing
    df_iter = pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates, 
        iterator=True,
        chunksize=chunksize,
    )

    # Flag to track the first chunk (used to create/replace the table)
    first = True
    for df_chunk in tqdm(df_iter):
        if first:
            # For the first chunk, create the table with its schema
            df_chunk.head(0).to_sql(
                name=target_table, 
                con=engine, 
                if_exists='replace'
            )
            
            first = False

        # Append this chunk to the table
        df_chunk.to_sql(
            name=target_table, 
            con=engine, 
            if_exists='append'
        )

    click.echo(f"✓ Successfully ingested data into {target_table}")

if __name__ == '__main__':
    run()

# get_ipython().system('uv add sqlalchemy')

# get_ipython().system('uv add tqdm')

# get_ipython().system('uv add psycopg2-binary')

# df = pd.read_csv(
#     url,
#     dtype=dtype,
#     parse_dates=parse_dates
# )


# df.head()


# df['tpep_pickup_datetime']


# print(pd.io.sql.get_schema(df, name='yellow_taxi_data', con=engine))


# df.head(0).to_sql(name='yellow_taxi_data', con=engine, if_exists='replace')
