import logging
from collections.abc import Generator
# from psycopg import ConnectionInfo, Connection, connect
import psycopg
from psycopg.rows import class_row
from dataclasses import dataclass
from typing import TypedDict
from collections import Counter

ANONYMYZE_POSTGRESQL_USER = "anon"

logger = logging.getLogger(__name__)

@dataclass
class ColumnInformation:
    table_schema: str # ie: public
    table_name: str
    column_name: str
    data_type: str
    is_nullable: bool
    # column_default           | 
    # character_maximum_length: int | 
    # character_octet_length   | 
    # numeric_precision        | 
    # numeric_precision_radix  | 
    # numeric_scale            | 
    # datetime_precision       | 
    # interval_type            | 
    # interval_precision       | 
    # character_set_catalog    | 
    # character_set_schema     | 
    # character_set_name       | 

    @property
    def name(self) -> str:
        return self.column_name

    @property
    def anonymize_function(self) -> str:
        """https://postgresql-anonymizer.readthedocs.io/en/stable/masking_functions/#"""
        return f"MASKED WITH VALUE ''CONFIDENTIAL'' "

    @property
    def masking_rule(self) -> str | None:
        """As long the field type is managed it should either return the rule
        to apply or remove the security rule on that field and return None only
        if the field type is not managed"""
        if self.data_type in ["character varying", "text"]:
            return (
                f"SECURITY LABEL FOR {ANONYMYZE_POSTGRESQL_USER} ON COLUMN "
                f"{self.table_name}.{self.column_name} "
                f"IS '{self.anonymize_function}';"
            )
        if self.data_type == "jsonb":
            return (

            )


@dataclass
class Table:
    name: str
    columns: dict[str, ColumnInformation]

@dataclass
class Schema:
    name: str
    tables: dict[str, Table]

    

# class ColumnsInformation(TypedDict):
#     name: str
#     column: ColumnInformation

# class TableInformation(TypedDict):
#     name: str
#     columns: ColumnsInformation


class Database:
    _connection: psycopg.Connection | None = None

    def __init__(self, dsn: str | psycopg.ConnectionInfo):
        self.dsn = dsn
        self._schemas: dict[str, Schema] = {}

    @property
    def connection(self) -> psycopg.Connection:
        if not self._connection:
            self._connection = psycopg.connect(self.dsn.pgconn)
        return self._connection

    @property
    def schemas(self) -> List[Schema]:
        if not self._schemas:
            self.parse_schemas_informations()
        return self._schemas.values()

    def parse_schemas_informations(self):
        cursor = self.connection.cursor(row_factory=class_row(ColumnInformation))
        columns = cursor.execute("""
            SELECT
                table_schema,
                table_name,
                column_name,
                data_type,
                is_nullable
            FROM
                information_schema.columns
            WHERE
                table_schema not in ('information_schema', 'pg_catalog')
        """)
        for column in columns:
            if column.table_schema not in self._schemas:
                self._schemas[column.table_schema] = Schema(
                    name=column.table_schema, tables={}
                )
            if column.table_name not in self._schemas[column.table_schema].tables:
                self._schemas[column.table_schema].tables[column.table_name] = Table(name=column.table_name, columns={})
            self._schemas[column.table_schema].tables[column.table_name].columns[column.column_name] = column


class MaskingRulesGenerator:
    
    def __init__(self, dsn: str | psycopg.ConnectionInfo, output: Path):
        self._database = Database(dsn)
        self._output = output

    def generate(self):
        ignored_types: List[str] = []
        with self._output.open("w") as masking_rule_file:
            for schema in self._database.schemas:
                for table in schema.tables.values():
                    for column in table.columns.values():
                        if column.masking_rule:
                            masking_rule_file.write(f"{column.masking_rule}\n")
                        else:
                            logger.info("No masking rule for column %s.%s (type %s)", table.name, column.name, column.data_type)
                            ignored_types.append(column.data_type)
        logger.warning("Following field types won't be anonymise: %s" % Counter(ignored_types).most_common(100))
