"""Verify the preserved 0.7.4 registration using a read-only FH2 database."""
import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import sqlite3

from build_dlc import connect_readonly

REGISTRATION = "56d370cd5a71e78a48a64964bd71cdc20737e0c3caed0d0c9ba39be6f7bee6aa"
IDENTITIES = {
    "Tracks": ("id", 10000),
    "Environments": ("Id", 10000),
    "Events": ("Id", 900000),
    "Races": ("Id", 900000),
    "BucketLists": ("ListId", 7),
    "BucketListChallenges": ("ChallengeId", 77),
}


def verify_in_memory(source, sql):
    with closing(sqlite3.connect(":memory:")) as candidate:
        source.backup(candidate)

        def snapshot():
            return {table: Counter(candidate.execute(f'SELECT * FROM "{table}"').fetchall())
                    for table in IDENTITIES}

        for table, (column, identity) in IDENTITIES.items():
            if candidate.execute(f'SELECT COUNT(*) FROM "{table}" WHERE "{column}" = ?',
                                 (identity,)).fetchone()[0]:
                raise ValueError(f"Database already contains {table} identity {identity}")
        before = snapshot()
        candidate.executescript("BEGIN;\n" + sql + "\nCOMMIT;")
        after = snapshot()
        for table, (column, identity) in IDENTITIES.items():
            if (before[table] - after[table] or sum((after[table] - before[table]).values()) != 1
                    or candidate.execute(f'SELECT COUNT(*) FROM "{table}" WHERE "{column}" = ?',
                                         (identity,)).fetchone()[0] != 1):
                raise ValueError(f"Unexpected registration changes to {table}")
        candidate.executescript("BEGIN;\n" + sql + "\nCOMMIT;")
        if snapshot() != after:
            raise ValueError("Repeated registration changed database rows")

        candidate.execute('UPDATE "Events" SET "Name" = ? WHERE "Id" = 900000', ("conflicting event",))
        candidate.commit()
        conflict = snapshot()
        try:
            candidate.executescript("BEGIN;\n" + sql + "\nCOMMIT;")
        except sqlite3.IntegrityError:
            candidate.rollback()
        else:
            raise ValueError("Registration accepted a conflicting event")
        if snapshot() != conflict:
            raise ValueError("Conflicting registration changed database rows")


def verify(database, registration):
    data = Path(registration).read_bytes()
    if sha256(data).hexdigest() != REGISTRATION:
        raise ValueError("SQL does not match the preserved Dunsfold 0.7.4 registration")
    with closing(connect_readonly(database)) as source:
        verify_in_memory(source, data.decode("utf-8-sig"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--registration", type=Path, required=True)
    args = parser.parse_args()
    verify(args.database, args.registration)
    print("Release SQL verified: additive rows, repeat registration and conflict rollback.")
