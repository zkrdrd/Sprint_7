import allure
import requests

from helpers.data import CourierAPI, StatusCode
from helpers.helpers import generate_random_string


@allure.step("Получаем данные для создания пользователя")
def courier_fill_data() -> dict[str, str]:
    return {
        "login": generate_random_string(10),
        "password": generate_random_string(10),
        "firstName": generate_random_string(10),
    }


@allure.step("Создание курьера и получение его id")
def create_courier_return_id() -> int:
    payload = courier_fill_data()
    requests.post(CourierAPI.COURIER, data=payload, timeout=30)
    login_resp = requests.post(CourierAPI.LOGIN, json=payload, timeout=30)
    return login_resp.json()["id"]


@allure.step("Создание курьера")
def register_new_courier_and_return_dict() -> tuple[dict[str, str], int] | None:
    payload = courier_fill_data()
    response = requests.post(
        CourierAPI.COURIER,
        data=payload,
        timeout=30,
    )

    if response.status_code == StatusCode.CREATED:
        return payload, response.status_code
