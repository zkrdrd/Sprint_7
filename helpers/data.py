class BaseURL:
    URL = "https://qa-scooter.praktikum-services.ru"


class CourierAPI:
    COURIER = f"{BaseURL.URL}/api/v1/courier"
    LOGIN = f"{BaseURL.URL}/api/v1/courier/login"
    DELETE = f"{BaseURL.URL}/api/v1/courier/"


class OrderAPI:
    ORDER = f"{BaseURL.URL}/api/v1/orders"
    ACCEPT = f"{BaseURL.URL}/api/v1/orders/accept/"
    TRACK = f"{BaseURL.URL}/api/v1/orders/track"


class StatusCode:
    CREATED = 201
    CONFLICT = 409
    BAD_REQUEST = 400
    OK = 200
    NOT_EXIST = 404


class OrderData:
    FULL_ORDER = {
        "firstName": "Naruto",
        "lastName": "Uchiha",
        "address": "Konoha, 142 apt.",
        "metroStation": 4,
        "phone": "+7 800 355 35 35",
        "rentTime": 5,
        "deliveryDate": "2020-06-06",
        "comment": "Saske, come back to Konoha",
        "color": [],
    }


class ErrorMessages:
    NOT_ENOUGH_DATA_TO_SEARCH = "Недостаточно данных для поиска"
    COURIER_WITH_THIS_ID_IS_NOT_EXIST = "Курьера с таким id не существует"
    ORDER_WITH_THIS_ID_IS_NOT_EXIST = "Заказа с таким id не существует"
    ORDER_NOT_FOUND = "Заказ не найден"
