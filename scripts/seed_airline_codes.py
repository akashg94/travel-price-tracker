import csv
import os
from typing import Optional

import pymysql

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "travel_price_tracker")

DATA_PATH = os.path.join("scripts", "airlines.dat")

def clean_code(x: str) -> Optional[str]:
    x = (x or "").strip()
    if not x or x == r"\N":
        return None
    return x

def main():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Missing {DATA_PATH}. Run: curl -L -o scripts/airlines.dat https://openflights.org/data/airlines.dat")

    conn = pymysql.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD,
        database=DB_NAME, autocommit=False, charset="utf8mb4"
    )

    insert_sql = """
    INSERT INTO airline_codes (iata_code, icao_code, airline_name, country, is_active)
    VALUES (%s, %s, %s, %s, %s)
    ON DUPLICATE KEY UPDATE
      icao_code = VALUES(icao_code),
      airline_name = VALUES(airline_name),
      country = VALUES(country),
      is_active = VALUES(is_active);
    """

    inserted = 0
    skipped = 0

    with conn.cursor() as cur:
        with open(DATA_PATH, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                # OpenFlights airlines.dat format:
                # 0 Airline ID
                # 1 Name
                # 2 Alias
                # 3 IATA
                # 4 ICAO
                # 5 Callsign
                # 6 Country
                # 7 Active (Y/N)
                if len(row) < 8:
                    skipped += 1
                    continue

                name = (row[1] or "").strip()
                iata = clean_code(row[3])
                icao = clean_code(row[4])
                country = clean_code(row[6])
                active = (row[7] or "").strip().upper()
                is_active = 1 if active == "Y" else 0

                # We only store rows that have an IATA code (2-3 chars commonly)
                if not iata or len(iata) not in (2, 3):
                    skipped += 1
                    continue
                if not name:
                    skipped += 1
                    continue

                cur.execute(insert_sql, (iata, icao, name, country, is_active))
                inserted += 1

        conn.commit()

    conn.close()
    print(f"Done. Upserted: {inserted}, skipped: {skipped}")

if __name__ == "__main__":
    main()
