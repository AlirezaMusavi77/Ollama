"""Offline maintenance on the WebUI host. Reads no model or user data remotely."""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

import phase4_memory as memory


def reindex(path):
    # mode=rw prevents accidentally creating a database at the wrong path.
    with closing(sqlite3.connect(Path(path).resolve().as_uri()+'?mode=rw',
                                 uri=True, timeout=10)) as db:
        db.execute('PRAGMA secure_delete=ON')
        db.execute('SELECT owner,kind,value FROM facts LIMIT 0')
        memory.migrate(db)
        owners = db.execute('SELECT DISTINCT owner FROM facts').fetchall()
        count = 0
        for (owner,) in owners:
            count += len(memory.index_owner(db, owner))
        total = db.execute('SELECT count(*) FROM facts').fetchone()[0]
        print('facts', total, 'indexed eligible records', count,
              'integrity',db.execute('PRAGMA integrity_check').fetchone()[0])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--database', required=True)
    reindex(parser.parse_args().database)
