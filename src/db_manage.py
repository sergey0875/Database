import os

import psycopg2


class DBManager:

    def __init__(self, db_params: dict = None):
        self.db_params = db_params or {
            "host": os.getenv("HOST"),
            "database": os.getenv("DATABASE"),
            "user": os.getenv("USER"),
            "password": os.getenv("PASSWORD"),
        }

    def _select(self, query: str, params: tuple = None) -> list[tuple]:
        con = psycopg2.connect(**self.db_params)
        try:
            with con:
                with con.cursor() as cur:
                    cur.execute(query, params)
                    return cur.fetchall()
        finally:
            con.close()

    def get_countries_and_aeroplanes_count(self) -> list[tuple]:
        """Список всех стран и количество самолётов в их воздушных пространствах."""
        return self._select("""
            SELECT c.name, COUNT(a.aeroplane_id)
            FROM countries c
            LEFT JOIN aeroplanes a ON c.country_id = a.country_id
            GROUP BY c.name;
        """)

    def get_all_aeroplanes(self) -> list[tuple]:
        """Список всех воздушных судов."""
        return self._select("""
            SELECT c.name, a.callsign, a.icao24, a.origin_country, a.altitude, a.velocity
            FROM aeroplanes a
            JOIN countries c ON a.country_id = c.country_id;
        """)

    def get_avg_speed(self) -> float:
        """Средняя скорость по самолётам."""
        rows = self._select(
            "SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL;"
        )
        return round(float(rows[0][0]), 2) if rows and rows[0][0] else 0.0

    def get_aeroplanes_with_higher_speed(self) -> list[tuple]:
        """Список всех самолётов, у которых скорость выше средней."""
        return self._select("""
            SELECT c.name, a.callsign, a.icao24, a.velocity
            FROM aeroplanes a
            JOIN countries c ON a.country_id = c.country_id
            WHERE a.velocity > (SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL);
        """)

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[tuple]:
        """Список всех самолётов, в позывном которых содержатся переданные символы."""
        return self._select(
            """
            SELECT c.name, a.callsign, a.icao24, a.origin_country, a.velocity
            FROM aeroplanes a
            JOIN countries c ON a.country_id = c.country_id
            WHERE a.callsign ILIKE %s;
            """,
            (f"%{keyword}%",),
        )
