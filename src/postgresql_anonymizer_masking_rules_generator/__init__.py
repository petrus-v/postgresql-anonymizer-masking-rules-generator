import logging
import argparse
import psycopg
from .rules import MaskingRulesGenerator
from pathlib import Path

logger = logging.getLogger(__name__)



def logging_params(parser):
    logging_group = parser.add_argument_group("Logging params")
    logging_group.add_argument("-l", "--logging-level", default="INFO")
    logging_group.add_argument(
        "--logging-format",
        default="%(asctime)s - %(levelname)s (%(module)s%(funcName)s): " "%(message)s",
    )

def create_file(file_path: str) -> Path:
    """Make sure file does not exists and create it with the given path"""
    file = Path(file_path)
    # if file.exists():
        # raise FileExistsError(f"File {file} already exists")
    file.parent.mkdir(parents=True, exist_ok=True)
    file.touch()
    return file


def main() -> None:

    parser = argparse.ArgumentParser(
        prog="postgresql-anonymizer-masking-rules-generator",
        description="CLI tool to generate PostgreSQL Anonymizer masking rules with an 'anonymize-everything-by-default' approach.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,

    )
    logging_params(parser)
    parser.add_argument(
        "pg_dsn",
        metavar="PG-DSN",
        type=psycopg.ConnectionInfo,
        help="PostgreSQL DSN: the connection string to connect to the database",
    )
    parser.add_argument(
        "output_masking_rule_file",
        metavar="OUTPUT",
        # type=argparse.FileType(mode="w"),
        type=create_file,
        help="The output masking rule file to generate",
    )
    arguments = parser.parse_args()
    logging.basicConfig(
        level=getattr(logging, arguments.logging_level.upper()),
        format=arguments.logging_format,
    )
    
    MaskingRulesGenerator(
        arguments.pg_dsn,
        arguments.output_masking_rule_file,
    ).generate()
