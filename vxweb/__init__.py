import sqlite3
if sqlite3.sqlite_version_info < (3, 31):          # some hosting servers ship an old SQLite
    import sys
    import pysqlite3
    sys.modules['sqlite3'] = pysqlite3
