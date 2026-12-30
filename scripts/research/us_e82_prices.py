"""Fetch only the historical price and action archive in a local read-only transaction."""

from unittest.mock import patch

from database.connection import get_sqlalchemy_engine
from scripts.research import us_e61_inputs as src
from scripts.research.us_e82_selection import DOC, OUT


def main():
    db = get_sqlalchemy_engine(db_name="alpha_trade")
    try:
        with patch.multiple(src, DOC=DOC, OUT=OUT):
            src.tapes(db)
    finally:
        db.dispose()


if __name__ == "__main__":
    main()
