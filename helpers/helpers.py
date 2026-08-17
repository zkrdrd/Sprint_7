import random
import string

import requests

from helpers.data import CourierAPI, StatusCode


def courier_fill_data() -> dict[str, str]:
    return {
        "login": generate_random_string(10),
        "password": generate_random_string(10),
        "firstName": generate_random_string(10),
    }


def create_courier_return_id() -> int:
    payload = courier_fill_data()
    requests.post(CourierAPI.COURIER, data=payload, timeout=30)
    del payload["firstName"]
    login_resp = requests.post(CourierAPI.LOGIN, json=payload, timeout=30)
    return login_resp.json()["id"]


def register_new_courier_and_return_dict() -> dict[str, str] | None:
    payload = courier_fill_data()
    response = requests.post(
        CourierAPI.COURIER,
        data=payload,
        timeout=30,
    )

    if response.status_code == StatusCode.CREATED:
        return payload


def generate_random_string(length) -> str:
    letters = string.ascii_lowercase
    random_string = "".join(random.choice(letters) for i in range(length))
    return random_string
