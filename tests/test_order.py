"""Создание заказа

Проверяет:

    - можно указать один из цветов — BLACK или GREY;
    - можно указать оба цвета;
    - можно совсем не указывать цвет;
    - тело ответа содержит track.
"""

# pylint: disable="import-error"
import allure

# pylint: enable="import-error"
import pytest
import requests

from helpers.data import OrderAPI, OrderData, StatusCode
from helpers.helpers import create_courier_return_id


@allure.feature("Создание заказа")
class TestCreateOrder:

    @allure.title("Создание заказа с разными вариантами цвета")
    @pytest.mark.parametrize(
        "color",
        [["BLACK"], ["GREY"], ["BLACK", "GREY"], []],
        ids=["BLACK", "GREY", "BLACK and GREY", "no color"],
    )
    def test_create_order_success(self, color: list):
        """ "Создание заказа с разными вариантами цвета"

        Args:
            color (list): colors
        """
        payload = OrderData.FULL_ORDER
        payload["color"] = color
        response = requests.post(OrderAPI.ORDER, json=payload, timeout=30)
        assert (
            response.status_code == StatusCode.CREATED
            and "track" in response.json()
            and isinstance(response.json()["track"], int)
        )


@allure.feature("Список заказов")
class TestOrderList:

    @allure.title("Получение списка заказов")
    def test_get_order_list(self):
        response = requests.get(OrderAPI.ORDER, timeout=30)
        assert (
            response.status_code == StatusCode.OK
            and "orders" in response.json()
            and isinstance(response.json()["orders"], list)
        )


@allure.feature("Принятие заказа")
class TestAcceptOrder:

    @allure.title("Успешное принятие заказа")
    def test_accept_order_success(self):
        courier_id = create_courier_return_id()
        create_order_resp = requests.post(
            OrderAPI.ORDER, json=OrderData.FULL_ORDER, timeout=30
        )
        accept_resp = requests.put(
            OrderAPI.ACCEPT + str(create_order_resp.json()["track"]),
            params={"courierId": courier_id},
            timeout=30,
        )
        print(accept_resp.json())
        assert accept_resp.status_code == StatusCode.OK and accept_resp.json() == {
            "ok": True
        }

    @allure.title("Ошибка при отсутствии courierId")
    def test_accept_order_missing_courier_id(self):
        create_order_resp = requests.post(
            OrderAPI.ORDER, json=OrderData.FULL_ORDER, timeout=30
        )
        accept_resp = requests.put(
            OrderAPI.ACCEPT + str(create_order_resp.json()["track"]), timeout=30
        )
        assert (
            accept_resp.status_code == StatusCode.BAD_REQUEST
            and "Недостаточно данных для поиска" in accept_resp.text
        )

    @allure.title("Ошибка при неверном courierId")
    def test_accept_order_invalid_courier_id(self):
        create_order_resp = requests.post(
            OrderAPI.ORDER, json=OrderData.FULL_ORDER, timeout=30
        )
        accept_resp = requests.put(
            OrderAPI.ACCEPT + str(create_order_resp.json()["track"]),
            params={"courierId": 999999},
            timeout=30,
        )
        assert (
            accept_resp.status_code == 404
            and "Курьера с таким id не существует" in accept_resp.text
        )

    @allure.title("Ошибка при отсутствии id заказа")
    def test_accept_order_missing_order_id(self):
        courier_id = create_courier_return_id()
        accept_resp = requests.put(
            OrderAPI.ACCEPT, params={"courierId": courier_id}, timeout=30
        )
        assert accept_resp.status_code == 404

    @allure.title("Ошибка при неверном id заказа")
    def test_accept_order_invalid_order_id(self):
        courier_id = create_courier_return_id()
        accept_resp = requests.put(
            OrderAPI.ACCEPT + "999999", params={"courierId": courier_id}, timeout=30
        )
        assert (
            accept_resp.status_code == 404
            and "Заказа с таким id не существует" in accept_resp.text
        )


@allure.feature("Получение заказа по номеру")
class TestGetOrderByTrack:

    @allure.title("Успешное получение заказа по track")
    def test_get_order_by_track_success(self):
        create_resp = requests.post(
            OrderAPI.ORDER, json=OrderData.FULL_ORDER, timeout=30
        )
        track = create_resp.json()["track"]
        get_resp = requests.get(
            OrderAPI.TRACK,
            params={"t": str(track)},
            timeout=30,
        )
        order = get_resp.json()
        assert (
            get_resp.status_code == StatusCode.OK
            and "order" in order
            or "track" in order
            and order["order"]["track"] == track
        )

    @allure.title("Ошибка при запросе без номера заказа")
    def test_get_order_without_track(self):
        response = requests.get(OrderAPI.TRACK, timeout=30)
        assert (
            response.status_code == StatusCode.BAD_REQUEST
            and "Недостаточно данных для поиска" in response.text
        )

    @allure.title("Ошибка при запросе с несуществующим номером")
    def test_get_order_invalid_track(self):
        response = requests.get(OrderAPI.TRACK, params={"t": 999999}, timeout=30)
        assert (
            response.status_code == StatusCode.NOT_EXIST
            and "Заказ не найден" in response.text
        )
