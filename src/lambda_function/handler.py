
import os
import tempfile
from pathlib import Path
from urllib.parse import unquote_plus

import boto3

from src.ingestion import convert_excel_to_csv
from src.loader import load_csv_to_postgres
from src.logger import get_logger

logger = get_logger(__name__)

s3_client = boto3.client("s3")


def lambda_handler(event, context):
    bucket = os.environ["DATA_LAKE_BUCKET"]
    raw_prefix = os.environ["RAW_PREFIX"]
    processed_prefix = os.environ["PROCESSED_PREFIX"]

    try:
        record = event["Records"][0]
        source_bucket = record["s3"]["bucket"]["name"]
        source_key = unquote_plus(record["s3"]["object"]["key"])

        if source_bucket != bucket:
            raise ValueError("Unexpected S3 bucket.")

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            if source_key.startswith(processed_prefix) and source_key.endswith(".csv"):

                input_path = temp_path / "input.csv"

                logger.info("Downloading existing CSV: %s", source_key)

                s3_client.download_file(
                    bucket,
                    source_key,
                    str(input_path),
                )

                records_loaded = load_csv_to_postgres(
                    input_path,
                    source_file=source_key,
                )

                return {
                    "statusCode": 200,
                    "body": {
                        "message": "CSV loaded into PostgreSQL",
                        "records_loaded": records_loaded,
                    },
                }

            if not source_key.startswith(raw_prefix):
                raise ValueError("The object is outside the raw prefix.")

            if not source_key.endswith(".xlsx"):
                raise ValueError("Unsupported file format.")

            filename = Path(source_key).stem
            output_key = f"{processed_prefix}{filename}.csv"

            input_path = temp_path / "input.xlsx"
            output_path = temp_path / "output.csv"

            logger.info("Downloading Excel file: %s", source_key)

            s3_client.download_file(
                bucket,
                source_key,
                str(input_path),
            )

            records_processed = convert_excel_to_csv(
                input_path,
                output_path,
            )

            logger.info("Uploading processed file: %s", output_key)

            s3_client.upload_file(
                str(output_path),
                bucket,
                output_key,
            )

            records_loaded = load_csv_to_postgres(
                output_path,
                source_file=output_key,
            )

            return {
                "statusCode": 200,
                "body": {
                    "message": "File processed successfully",
                    "output_key": output_key,
                    "records_processed": records_processed,
                    "records_loaded": records_loaded,
                },
            }

    except Exception:
        logger.exception("Lambda processing failed.")
        raise



