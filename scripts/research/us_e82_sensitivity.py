"""Supplementary withdrawal of each main portfolio's own leading contributors."""

from unittest.mock import patch

from scripts.research import us_e81_sensitivity as stress
from scripts.research.us_e82_selection import DOC, OUT

if __name__ == "__main__":
    with patch.multiple(stress, DOC=DOC, OUT=OUT), patch.object(stress.replay.engine.e62, "DOC", OUT):
        stress.main()
