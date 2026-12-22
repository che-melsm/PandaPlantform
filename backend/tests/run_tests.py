"""Do not report the manual API probes in this directory as passing tests.

The ``test_*.py`` files here are manual HTTP probes without assertions. They
need a running local backend and prepared fixture data, and some may change
that data. No probe is imported or executed by this entry point.
"""

import sys


def main():
    print("backend/tests contains manual HTTP probes, not an automated test suite.")
    print("No probes were run, so no tests have passed.")
    print("Review README.md before running an individual probe against a local instance.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
