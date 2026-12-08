import os
import time

import psycopg2
from dotenv import load_dotenv

from src.api import APIAdapter

load_dotenv()

DB_PARAMS = {
    "host": os.getenv("HOST"),
    "database": os.getenv("DATABASE"),
    "user": os.getenv("USER"),
    "password": os.getenv("PASSWORD"),
}


def load(country_):
    adapter = APIAdapter()
    con = psycopg2.connect(**DB_PARAMS)

    try:
        with con:
            with con.cursor() as cur:
                # Создаю таблицы
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS countries (
                        country_id SERIAL PRIMARY KEY,
                        name VARCHAR(100) UNIQUE NOT NULL
                    );
                """)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS aeroplanes (
                        aeroplane_id SERIAL PRIMARY KEY,
                        icao24 VARCHAR(10),
                        callsign VARCHAR(20),
                        origin_country VARCHAR(100),
                        longitude FLOAT,
                        latitude FLOAT,
                        altitude FLOAT,
                        velocity FLOAT,
                        country_id INT REFERENCES countries(country_id) ON DELETE CASCADE
                    );
                """)

                # Очищаю таблицы перед свежей загрузкой, чтобы не было дубликатов
                cur.execute(
                    "TRUNCATE TABLE aeroplanes, countries RESTART IDENTITY CASCADE;"
                )

                #  Загружаю данные по каждой стране через APIAdapter
                for country in country_:
                    cur.execute(
                        "INSERT INTO countries (name) VALUES (%s) RETURNING country_id;",
                        (country,),
                    )
                    country_id = cur.fetchone()[0]

                    states = adapter.get_aeroplanes(country) or []
                    time.sleep(1)
                    added = 0
                    for p in states:
                        # False означает, что самолёт в воздухе
                        if p[8] is False:
                            callsign = (p[1] or "").strip()
                            cur.execute(
                                """
                                INSERT INTO aeroplanes (
                                    icao24, callsign, origin_country,
                                    longitude, latitude, altitude, velocity, country_id
                                )
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                                """,
                                (
                                    p[0],
                                    callsign,
                                    p[2],
                                    p[5],
                                    p[6],
                                    p[7],
                                    p[9],
                                    country_id,
                                ),
                            )
                            added += 1

                    print(f"{country}: добавлено самолётов в воздухе — {added}")
    finally:
        con.close()
