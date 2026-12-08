from src.db_manage import DBManager
from src.config import load


def main():
  country = ["Russia", "Germany", "France", "Spain", "Canada"]

  load(country)
  db = DBManager()

  print(
      "Страны и количество самолётов:", db.get_countries_and_aeroplanes_count()
  )
  print("Всего самолётов:", len(db.get_all_aeroplanes()))
  print("Средняя скорость:", db.get_avg_speed())
  print("Скорость выше средней:", len(db.get_aeroplanes_with_higher_speed()))
  print("Самолёты по ключевому слову 'ACA':", db.get_aeroplanes_with_keyword("ACA"))


if __name__ == "__main__":
  main()
