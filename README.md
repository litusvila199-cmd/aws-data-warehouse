# AWS Data Warehouse

Proyecto de ingeniería de datos en AWS que implementa un pipeline ETL para procesar el conjunto de datos **Online Retail** y almacenarlo en una base de datos PostgreSQL.

El proyecto utiliza servicios de AWS para gestionar la ingesta, el procesamiento y el almacenamiento de los datos. La infraestructura se define mediante AWS CloudFormation y el código está organizado en módulos Python para facilitar su mantenimiento y reutilización.

## 1. Objetivo del proyecto

El objetivo es construir un pipeline de datos que permita:

- Almacenar los archivos originales en Amazon S3.
- Procesar archivos Excel y convertirlos a formato CSV mediante Python.
- Automatizar la ejecución del procesamiento mediante AWS Lambda y notificaciones de Amazon S3.
- Almacenar los archivos procesados en Amazon S3.
- Cargar los datos en una base de datos PostgreSQL alojada en Amazon RDS.
- Definir y gestionar la infraestructura mediante AWS CloudFormation.
- Aplicar controles de acceso mediante AWS IAM.
- Automatizar comprobaciones de calidad del código y pruebas mediante GitHub Actions.

El proyecto utiliza el dataset Online Retail como fuente de datos para construir una tabla de staging y permitir posteriores consultas SQL.

## 2. Arquitectura del proyecto

La arquitectura utiliza Amazon S3 como almacenamiento de datos, AWS Lambda para ejecutar el procesamiento y Amazon RDS PostgreSQL como destino de los datos.

### Flujo del pipeline

```mermaid
flowchart TD
    A["Online Retail.xlsx"] --> B["Amazon S3 - Raw"]
    B --> C["Notificación de S3"]
    C --> D["AWS Lambda"]
    D --> E["ingestion.py - Excel a CSV"]
    E --> F["Amazon S3 - Processed"]
    D --> G["loader.py"]
    G --> H["database.py"]
    H --> I["Amazon RDS - PostgreSQL"]
    I --> J["staging_online_retail"]
    J --> K["Consultas SQL"]
```

### Funcionamiento

1. **Ingesta:** el archivo original Online Retail.xlsx se almacena en el prefijo `raw/` de Amazon S3.
2. **Activación:** una notificación de S3 para los archivos Excel del prefijo raw invoca la función Lambda.
3. **Procesamiento:** Lambda ejecuta el código Python encargado de leer el Excel y convertirlo a CSV.
4. **Almacenamiento:** el archivo CSV resultante se guarda en el prefijo `processed/` de S3.
5. **Carga:** el proceso de carga utiliza el CSV y los módulos de conexión a PostgreSQL para insertar los registros en la base de datos.
6. **Análisis:** los datos almacenados en PostgreSQL quedan disponibles para realizar consultas SQL.

La función Lambda también contempla la ruta de procesamiento de archivos CSV para realizar la carga en PostgreSQL.

## 3. Servicios de AWS utilizados

### Amazon S3

Se utiliza como Data Lake para almacenar los archivos originales y procesados.

Estructura lógica del bucket:

```text
aws-data-warehouse/
│
├── raw/
│   └── Online Retail.xlsx
│
├── processed/
│   └── Online Retail.csv
│
└── deployment/
    └── lambda-package.zip
```

- `raw/`: contiene los datos originales.
- `processed/`: contiene los datos transformados.
- `deployment/`: contiene el paquete de despliegue de Lambda.

### AWS Lambda

Ejecuta el procesamiento del pipeline sin necesidad de administrar servidores.

La función Lambda:

- Recibe los eventos de S3 configurados para los archivos Excel.
- Obtiene los archivos desde el bucket.
- Ejecuta el procesamiento mediante los módulos Python.
- Genera el archivo CSV y lo almacena en S3.
- Contempla la carga de archivos CSV en PostgreSQL.

Configuración utilizada:

- Runtime: Python 3.14.
- Arquitectura: x86_64.
- Memoria: 2048 MB.
- Timeout: 300 segundos.

### Amazon RDS PostgreSQL

Se utiliza como base de datos relacional para almacenar los datos procesados.

La base de datos contiene una tabla de staging llamada `staging_online_retail`, diseñada para almacenar los registros del dataset.

La tabla incluye los siguientes campos:

| Campo | Tipo |
|---|---|
| source_file | VARCHAR(255) |
| source_row_number | BIGINT |
| invoice_no | VARCHAR(20) |
| stock_code | VARCHAR(20) |
| description | TEXT |
| quantity | INTEGER |
| invoice_date | TIMESTAMP |
| unit_price | NUMERIC(10,2) |
| customer_id | INTEGER |
| country | VARCHAR(100) |

Se utiliza una restricción de unicidad sobre `source_file` y `source_row_number` para evitar insertar dos veces el mismo registro de un archivo.

### AWS IAM

IAM gestiona los permisos necesarios para que Lambda pueda acceder a los recursos de AWS.

El rol de ejecución de Lambda dispone de permisos para:

- Leer objetos del prefijo `raw/`.
- Leer objetos del prefijo `processed/`.
- Escribir objetos en el prefijo `processed/`.
- Generar registros de ejecución en Amazon CloudWatch Logs.

Los permisos se definen siguiendo el principio de mínimo privilegio, limitando el acceso a los recursos necesarios para el funcionamiento de la aplicación.

### AWS CloudFormation

CloudFormation permite definir y desplegar la infraestructura mediante Infrastructure as Code (IaC).

El proyecto contiene plantillas YAML independientes para organizar los recursos:

- `iam.yml`: rol y permisos de ejecución de Lambda.
- `lambda.yml`: configuración y despliegue de la función Lambda.
- `rds_postgres.yml`: infraestructura de la base de datos PostgreSQL.

## 4. Tecnologías y herramientas

| Tecnología | Utilización |
|---|---|
| Python | Desarrollo del pipeline ETL |
| Amazon S3 | Almacenamiento de datos raw y processed |
| AWS Lambda | Ejecución del procesamiento |
| Amazon RDS | Base de datos PostgreSQL |
| PostgreSQL | Almacenamiento y consultas SQL |
| AWS IAM | Gestión de permisos y roles |
| AWS CloudFormation | Infrastructure as Code |
| Git y GitHub | Control de versiones |
| GitHub Actions | Integración continua (CI) |
| pytest | Pruebas automatizadas |
| Ruff | Análisis y calidad del código |
| SQL | Definición de tablas y consultas |
| pg8000 | Conexión Python con PostgreSQL |
| pandas / openpyxl | Procesamiento de datos y lectura de Excel |

## 5. Estructura del repositorio

```text
aws-data-warehouse/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── data/
│   └── raw/
│       └── Online Retail.xlsx
│
├── infrastructure/
│   ├── iam.yml
│   ├── lambda.yml
│   └── rds_postgres.yml
│
├── sql/
│   └── staging.sql
│
├── src/
│   ├── lambda_function/
│   │   ├── __init__.py
│   │   └── handler.py
│   ├── __init__.py
│   ├── database.py
│   ├── ingestion.py
│   ├── loader.py
│   └── logger.py
│
├── tests/
│   └── test_ingestion.py
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

### Descripción de los módulos principales

**`src/ingestion.py`**

Contiene la lógica de ingesta y transformación. Se encarga de leer el archivo Excel y convertirlo a CSV.

**`src/lambda_function/handler.py`**

Es el punto de entrada de AWS Lambda. Gestiona los eventos recibidos, coordina el procesamiento de los archivos y ejecuta las operaciones correspondientes del pipeline.

**`src/loader.py`**

Gestiona la lectura del CSV y la inserción de los registros en PostgreSQL. Utiliza inserciones por lotes para procesar los registros de forma eficiente.

**`src/database.py`**

Centraliza la conexión con PostgreSQL utilizando el controlador `pg8000`.

**`src/logger.py`**

Centraliza la configuración del registro de eventos y mensajes de ejecución para facilitar el seguimiento del pipeline.

**`sql/staging.sql`**

Contiene la definición SQL de la tabla de staging utilizada para almacenar los registros de Online Retail.

**`tests/test_ingestion.py`**

Contiene las pruebas automatizadas relacionadas con la lógica de ingesta.

**`infrastructure/`**

Contiene las plantillas CloudFormation para definir los recursos de AWS.

**`.github/workflows/ci.yml`**

Define el workflow de integración continua de GitHub Actions.

**`pyproject.toml`**

Centraliza la configuración de herramientas de desarrollo y calidad del código.

**`requirements.txt` y `requirements-dev.txt`**

Separan las dependencias necesarias para la ejecución de la aplicación de las herramientas utilizadas durante el desarrollo y las pruebas.

## 6. Procesamiento y carga de datos

El pipeline está organizado en diferentes responsabilidades para separar la transformación, la conexión con la base de datos y la carga.

### Ingesta y transformación

El archivo Excel se lee mediante Python y se transforma a CSV. El resultado se almacena en Amazon S3 para mantener separados los datos originales de los procesados.

### Carga en PostgreSQL

El módulo `loader.py` utiliza `csv.DictReader` para leer los registros del archivo CSV.

Durante la carga:

- Se convierten los valores a sus tipos correspondientes.
- Las fechas se procesan como valores `TIMESTAMP`.
- Los precios se gestionan mediante `Decimal` para conservar la precisión numérica.
- Los registros se insertan mediante lotes de 1.000 filas.
- Se utiliza `ON CONFLICT DO NOTHING` para evitar duplicados cuando se produce un conflicto con la restricción de unicidad.
- Se gestionan las operaciones de confirmación y rollback de las transacciones.

La conexión con PostgreSQL se centraliza en `database.py`, evitando duplicar la lógica de conexión en diferentes módulos.

## 7. Consultas SQL

Una vez cargados los datos en la tabla `staging_online_retail`, se pueden realizar consultas para analizar la información.

Algunos ejemplos de análisis:

**Ventas por país**

```sql
SELECT
    country,
    SUM(quantity * unit_price) AS total_sales
FROM staging_online_retail
GROUP BY country
ORDER BY total_sales DESC;
```

**Productos más vendidos por cantidad**

```sql
SELECT
    stock_code,
    description,
    SUM(quantity) AS total_quantity
FROM staging_online_retail
GROUP BY stock_code, description
ORDER BY total_quantity DESC
LIMIT 10;
```

**Ingresos por mes**

```sql
SELECT
    DATE_TRUNC('month', invoice_date) AS sales_month,
    SUM(quantity * unit_price) AS total_sales
FROM staging_online_retail
GROUP BY sales_month
ORDER BY sales_month;
```

Estas consultas permiten practicar agregaciones, agrupaciones, funciones de fecha y análisis de datos utilizando PostgreSQL.

## 8. Configuración y dependencias

El proyecto utiliza variables de entorno para gestionar la configuración y las credenciales de conexión.

El archivo `.env.example` sirve como plantilla de configuración.

Variables principales:

```text
DATA_LAKE_BUCKET=
RAW_PREFIX=
PROCESSED_PREFIX=

DB_HOST=
DB_PORT=5432
DB_NAME=
DB_USER=
DB_PASSWORD=
```

Las credenciales reales se mantienen fuera del repositorio mediante `.env` y las variables de entorno configuradas para el despliegue de Lambda.

Para instalar las dependencias de ejecución:

```bash
pip install -r requirements.txt
```

Para instalar también las dependencias de desarrollo:

```bash
pip install -r requirements-dev.txt
```

## 9. Calidad del código e integración continua

El proyecto incorpora GitHub Actions para automatizar comprobaciones durante el desarrollo.

El workflow se encuentra en:

```text
.github/workflows/ci.yml
```

Se utilizan:

- **pytest:** para ejecutar las pruebas automatizadas.
- **Ruff:** para analizar el código y aplicar comprobaciones de calidad.

La configuración de estas herramientas se centraliza en `pyproject.toml`.

Esto permite mantener un flujo de desarrollo más consistente y detectar problemas antes de integrar cambios en la rama principal.

## 10. Seguridad y buenas prácticas

El proyecto incorpora diferentes medidas para gestionar los recursos y la configuración:

- Gestión de permisos mediante AWS IAM.
- Uso de roles de ejecución para Lambda.
- Separación de datos originales y procesados en S3.
- Uso de variables de entorno para la configuración.
- Exclusión de credenciales y archivos locales mediante `.gitignore`.
- Definición de infraestructura mediante CloudFormation.
- Separación del código en módulos con responsabilidades específicas.
- Pruebas automatizadas y análisis estático del código.

## 11. Conclusión

Este proyecto permite aplicar conceptos fundamentales de Data Engineering utilizando servicios de AWS y herramientas de desarrollo habituales en un entorno profesional.

A través de su arquitectura se trabajan diferentes etapas de un pipeline ETL: ingesta de datos, transformación, almacenamiento en S3, ejecución serverless con Lambda y carga en una base de datos PostgreSQL.

También incorpora Infrastructure as Code mediante CloudFormation, control de accesos con IAM e integración continua mediante GitHub Actions.

El resultado es un proyecto orientado a demostrar conocimientos prácticos de Python, SQL, AWS, bases de datos, automatización y desarrollo de pipelines de datos.