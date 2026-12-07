CREATE TABLE IF NOT EXISTS staging_online_retail (
    source_file VARCHAR(255) NOT NULL,
    source_row_number BIGINT NOT NULL,

    invoice_no VARCHAR(20),
    stock_code VARCHAR(20),
    description TEXT,
    quantity INTEGER,
    invoice_date TIMESTAMP,
    unit_price NUMERIC(10, 2),
    customer_id INTEGER,
    country VARCHAR(100),

    CONSTRAINT uq_staging_source_row
        UNIQUE (source_file, source_row_number)
);