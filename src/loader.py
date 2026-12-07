
import csv
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from src.database import get_connection
from src.logger import get_logger

logger = get_logger(__name__)


def load_csv_to_postgres(
    csv_path: Path,
    source_file: str,
) -> int:

    connection = get_connection()
    records_loaded = 0

    try:
        cursor = connection.cursor()

        with csv_path.open(
            mode="r",
            newline="",
            encoding="utf-8",
        ) as csv_file:

            reader = csv.DictReader(csv_file)
            batch = []

            for row_number, row in enumerate(reader, start=2):

                record = (
                    source_file,
                    row_number,
                    row["InvoiceNo"] or None,
                    row["StockCode"] or None,
                    row["Description"] or None,
                    int(row["Quantity"]),
                    datetime.strptime(
                        row["InvoiceDate"],
                        "%Y-%m-%d %H:%M:%S",
                    ),
                    Decimal(row["UnitPrice"]),
                    int(row["CustomerID"])
                    if row["CustomerID"]
                    else None,
                    row["Country"] or None,
                )

                batch.append(record)

                if len(batch) == 1000:
                    cursor.executemany(
                        """
                        INSERT INTO staging_online_retail (
                            source_file,
                            source_row_number,
                            invoice_no,
                            stock_code,
                            description,
                            quantity,
                            invoice_date,
                            unit_price,
                            customer_id,
                            country
                        )
                        VALUES (
                            %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s
                        )
                        ON CONFLICT (
                            source_file,
                            source_row_number
                        ) DO NOTHING
                        """,
                        batch,
                    )

                    records_loaded += len(batch)
                    batch.clear()

            if batch:
                cursor.executemany(
                    """
                    INSERT INTO staging_online_retail (
                        source_file,
                        source_row_number,
                        invoice_no,
                        stock_code,
                        description,
                        quantity,
                        invoice_date,
                        unit_price,
                        customer_id,
                        country
                    )
                    VALUES (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s
                    )
                    ON CONFLICT (
                        source_file,
                        source_row_number
                    ) DO NOTHING
                    """,
                    batch,
                )

                records_loaded += len(batch)

        connection.commit()

        logger.info(
            "CSV loading completed. Rows processed: %s",
            records_loaded,
        )

        return records_loaded

    except Exception:
        connection.rollback()
        logger.exception("Failed to load CSV into PostgreSQL.")
        raise

    finally:
        connection.close()
