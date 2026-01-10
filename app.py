from datetime import datetime
from typing import Optional

from utils import catch_exception
from ya_schedule import YaSchedule


class Application:
    def __init__(self, api_key: str, api_key_geo: str) -> None:
        self.schedule_api = YaSchedule(api_key=api_key, api_key_geo=api_key_geo)

    @staticmethod
    def show_menu() -> None:
        print("1. Посмотреть расписание")
        print("2. посмотреть станции в городе")
        print("3. Выход")

    @catch_exception("Ввод информации о рейсах с пересадками")
    def __input_transfers(self) -> Optional[str]:
        transfers_input = input("Включать маршруты с пересадками? (д/н): ")
        if transfers_input not in ("yes", "no", "y", "n", "д", "да", "н", "нет"):
            raise ValueError("Нужно ввести один из вариантов (д/н)")
        return transfers_input

    @catch_exception("Ввод инофрмации о городе")
    def __input_city(self, city_type: str) -> Optional[str]:
        city = input(f"Введите город {city_type}: ")
        if not city:
            raise ValueError(f"Необходимо ввести город {city_type}")
        return city

    @catch_exception("Ввод инофрмации о расстоянии станций от города ")
    def __input_dist(self) -> Optional[str]:
        dist = input(f"Введите радиус поиска станций : ")
        if not dist:
            raise ValueError(f"Необходимо ввести радиус поиска станций числами ")
        if not dist.isdigit():
            raise ValueError(f"ввели не число, введи число ")
        if int(dist) > 50 or 1 > int(dist) :
            raise ValueError(f" радиус поиска от 1 до 50 км ")

        return dist

    @catch_exception("Ввод информации о типе транспорта")
    def __input_transport_type(self) -> Optional[tuple[str, bool]]:
        transport_type = input("Введите тип транспорта: ")
        if transport_type not in [
            "plane",
            "bus",
            "train",
            "suburban",
            "water",
            "helicopter",
            "",
            None,
        ]:
            raise ValueError(
                "Тип траспорта может быть одним из этих - plane, bus, train, suburban, water, helicopter, либо пустая строка"
            )
        return transport_type, True

    @catch_exception("Ввод информации о дате")
    def __input_date(self) -> Optional[tuple[str, bool]]:
        date = input("Введите дату отправления (YYYY-MM-DD): ")
        if date:
            try:
                datetime.strptime(date, "%Y-%M-%d")
            except Exception:
                raise ValueError("Введенная дата не соответствует формату (YYYY-MM-DD)")
        return date, True

    def __get_schedule(self) -> Optional[dict]:
        city_from = self.__input_city(city_type="отправления")
        while not city_from:
            city_from = self.__input_city("отправления")

        city_to = self.__input_city(city_type="назначения")
        while not city_to:
            city_to = self.__input_city("назначения")

        date = self.__input_date()
        while not date:
            date = self.__input_date()

        transport_type = self.__input_transport_type()
        while not transport_type:
            transport_type = self.__input_transport_type()

        transfers_input = self.__input_transfers()
        while not transfers_input:
            transfers_input = self.__input_transfers()

        transfers = False
        if (
            transfers_input == "д"
            or transfers_input == "да"
            or transfers_input == "y"
            or transfers_input == "yes"
        ):
            transfers = True

        return self.schedule_api.get_schedule(
            city_from=city_from,
            city_to=city_to,
            date=date[0],
            transport_types=transport_type[0],
            transfers=transfers,
        )


    def __get_stations(self) -> Optional[dict]:
        city_from = self.__input_city(city_type=" по которому нужен список станций")
        while not city_from:
            city_from = self.__input_city("по которому нужен список станций")

        dist = self.__input_dist()
        while not dist:
            dist = self.__input_dist()

        return self.schedule_api._get_stations_info(
            city_from = city_from,
            dist = dist
            )


    def __show_schedule(self, schedule_info: Optional[dict]) -> None:
        if not schedule_info:
            print("Не удалось получить расписание. Попробуйте снова.")
            return

        counter = 1
        for sch in schedule_info.get("segments", []):
            print(
                f"{counter}. {sch.get('thread').get('title')} - {sch.get('thread').get('number')}"
            )
            print(
                f"\t{sch.get('thread').get('transport_type')} - {sch.get('thread').get('vehicle')}"
            )
            print(f"\t{sch.get('departure')} - {sch.get('arrival')}")
            print()
            counter += 1


    def __show_city_stations(self, stations_info: Optional[dict]) -> None:
        if not stations_info:
            print("Не удалось получить список станций в городе. Попробуйте снова.")
            return
        print(f"\n\t всего станций нашлось {stations_info.get("pagination").get("total")}")
        counter = 1
        for sch in stations_info.get("stations", []):

            print(
                f"\n{counter}. {sch.get('title')} - {sch.get('station_type_name')} -{sch.get('transport_type') }"
            )
            print()
            counter += 1



    def run(self) -> None:
        while True:
            Application.show_menu()

            try:
                user_input = int(input())
                if user_input not in [1, 2, 3]:
                    raise ValueError("Такого пункта в меню нет!")
            except Exception:
                print("Необходимо выбрать существующий пункт меню!")
                continue

            if user_input == 1:
                self.__show_schedule(self.__get_schedule())
            elif user_input ==2:
                self.__show_city_stations(self.__get_stations())
            elif user_input == 3:
                return
