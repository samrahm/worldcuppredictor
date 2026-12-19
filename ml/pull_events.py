import os
import requests

from dotenv import load_dotenv
from collector.db import COLUMNS, connect, insert_events

load_dotenv()

URL = os.getenv("SUPABASE_URL", "").strip()
KEY = os.getenv("SUPABASE_SERVICE_KEY", "").strip()

HEADERS = {
    "apikey": KEY
}


def fetch_all(page=1000):
    rows, start = [], 0

    while True:
        r = requests.get(
            f"{URL}/rest/v1/study_events",
            headers=HEADERS,
            timeout=60,
            params={
                "select": ",".join(COLUMNS),
                "order": "id",
                "limit": page,
                "offset": start
            },
        )

        if not r.ok:
            print("Status:", r.status_code)
            print("Supabase response:", r.text)
            raise Exception("Supabase request failed")
        batch = r.json()
        rows += batch

        if len(batch) < page:
            return rows

        start += page


if __name__ == "__main__":
    rows = fetch_all()
    con = connect()
    con.execute("DELETE FROM events")
    insert_events(con, rows)
    con.close()

    print(f"{len(rows)} events pulled")