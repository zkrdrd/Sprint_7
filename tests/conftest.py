import pytest
import requests

from helpers.data import CourierAPI, StatusCode


@pytest.fixture()
def delete_courier(request):
    yield
    test_payload = getattr(request.node, "payload", None)
    test_response = getattr(request.node.response, "response", None)
    if test_response != StatusCode.OK or test_response != StatusCode.CREATED:
        return
    login_resp = requests.post(CourierAPI.LOGIN, data=test_payload, timeout=30)
    requests.delete(
        CourierAPI.COURIER + f'/{str(login_resp.json()["id"])}',
        timeout=30,
    )
