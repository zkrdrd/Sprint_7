# pylint: disable="import-error"
import allure

# pylint: enable="import-error"
import pytest
import requests

from helpers.api_methods import (
    courier_fill_data,
    register_new_courier_and_return_dict,
)
from helpers.data import CourierAPI, StatusCode
from helpers.helpers import (
    generate_random_string,
)


@allure.feature("Создание курьера")
class TestCreateCourier:

    @allure.title("Успешное создание курьера")
    def test_create_courier(self, request, delete_courier):
        """курьера можно создать"""
        request.node.payload = courier_fill_data()
        payload = request.node.payload
        request.node.response = requests.post(
            CourierAPI.COURIER, data=payload, timeout=30
        )
        response = request.node.response
        assert response.status_code == StatusCode.CREATED and response.json() == {
            "ok": True
        }

    @allure.title("Нельзя создать двух одинаковых курьеров")
    def test_create_duplicate_courier(self, request, delete_courier):
        """нельзя создать двух одинаковых курьеров"""
        request.node.payload = courier_fill_data()
        payload = request.node.payload
        request.node.response = requests.post(
            CourierAPI.COURIER, data=payload, timeout=30
        )
        response = request.node.response
        response_duplicate = requests.post(CourierAPI.COURIER, data=payload, timeout=30)
        assert (
            response.status_code == StatusCode.CREATED
            and response_duplicate.status_code == StatusCode.CONFLICT
        )

    @allure.title("Ошибка при отсутствии обязательного поля")
    @pytest.mark.parametrize(
        "forgot_fields",
        ["login", "password", "firstName"],
    )
    def test_create_full_all_fields(self, forgot_fields: str):
        """если одного из полей нет, запрос возвращает ошибку

        Args:
            api_request (dict): request
        """
        payload = courier_fill_data()
        del payload[forgot_fields]
        response = requests.post(CourierAPI.COURIER, data=payload, timeout=30)
        assert response.status_code == StatusCode.BAD_REQUEST

    @allure.title("Ошибка при создании курьера с существующим логином")
    def test_create_duplicate_login_courier(self, request, delete_courier):
        """если создать пользователя с логином, который уже есть, возвращается ошибка"""
        request.node.payload = courier_fill_data()
        payload = request.node.payload
        payload_duplicate = {
            "login": payload["login"],
            "password": generate_random_string(10),
            "firstName": generate_random_string(10),
        }
        request.node.response = requests.post(
            CourierAPI.COURIER, data=payload, timeout=30
        )
        response = request.node.response
        response_duplicate = requests.post(
            CourierAPI.COURIER, data=payload_duplicate, timeout=30
        )
        assert (
            response.status_code == StatusCode.CREATED
            and response_duplicate.status_code == StatusCode.CONFLICT
        )


@allure.feature("Логин курьера")
class TestLoginCourier:
    @allure.title("Успешная авторизация")
    def test_autorization_courier(self, request, delete_courier):
        """курьер может авторизоваться"""
        request.node.payload = register_new_courier_and_return_dict()
        request.node.response = StatusCode.OK
        payload = request.node.payload
        response_login = requests.post(CourierAPI.LOGIN, data=payload, timeout=30)
        assert (
            response_login.status_code == StatusCode.OK
            and response_login.json()
            and isinstance(response_login.json()["id"], int)
        )

    @allure.title("Ошибка при отсутствии обязательного поля")
    @pytest.mark.parametrize(
        "delete_field",
        ["login", "password"],
    )
    def test_login_full_all_fields(self, delete_field: str, request, delete_courier):
        """для авторизации нужно передать все обязательные поля

        Args:
            delete_field (str): field to delete
        """
        request.node.payload, request.node.response = (
            register_new_courier_and_return_dict()
        )
        payload = request.node.payload
        del payload[delete_field]
        response = requests.post(CourierAPI.LOGIN, data=payload, timeout=30)
        assert response.status_code == StatusCode.BAD_REQUEST

    @allure.title("Ошибка при неверном логине или пароле")
    @pytest.mark.parametrize(
        "incorrect_field",
        ["login", "password"],
    )
    def test_incorrect_data_autorization_courier(
        self, incorrect_field: str, delete_courier, request
    ):
        """если авторизоваться под несуществующим пользователем, запрос возвращает ошибку"""
        request.node.payload, request.node.response = (
            register_new_courier_and_return_dict()
        )
        payload = request.node.payload
        payload[incorrect_field] = generate_random_string(10)
        response = requests.post(CourierAPI.LOGIN, data=payload, timeout=30)
        assert response.status_code == StatusCode.NOT_EXIST

    @allure.title("Ошибка при авторизации под несуществующим пользователем")
    def test_login_user_not_exist(self):
        """если авторизоваться под несуществующим пользователем, запрос возвращает ошибку"""
        payload = courier_fill_data()
        response = requests.post(CourierAPI.LOGIN, data=payload, timeout=30)
        assert response.status_code == StatusCode.NOT_EXIST


@allure.feature("Удаление курьера")
class TestDeleteCourier:

    @allure.title("Успешное удаление курьера")
    def test_delete_courier(self):
        payload, _ = register_new_courier_and_return_dict()
        login_resp = requests.post(CourierAPI.LOGIN, json=payload, timeout=30)
        delete_resp = requests.delete(
            CourierAPI.DELETE + str(login_resp.json()["id"]), timeout=30
        )
        assert delete_resp.status_code == 200 and delete_resp.json() == {"ok": True}

    @allure.title("Ошибка при удалении без id")
    def test_delete_courier_without_id(self):
        response = requests.delete(CourierAPI.DELETE, timeout=30)
        assert (
            response.status_code == 400
            or response.status_code == 404
            and response.text != ""
        )

    @allure.title("Ошибка при удалении с несуществующим id")
    def test_delete_courier_invalid_id(self):
        response = requests.delete(CourierAPI.DELETE + "999999", timeout=30)
        assert response.status_code == 404 and "Курьера с таким id нет" in response.text
