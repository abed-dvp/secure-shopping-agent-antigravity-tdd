# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import pytest

from app.agent import DISCOUNT_CODES, redeem_discount_code


@pytest.fixture(autouse=True)
def reset_discount_codes():
    # Reset used status before each test
    for code in DISCOUNT_CODES:
        DISCOUNT_CODES[code]["used_by"] = None
    yield


def test_redeem_discount_code_success():
    res = redeem_discount_code("user123", "WELCOME50")
    assert "Success" in res
    assert "WELCOME50" in res
    assert "50% off" in res
    assert DISCOUNT_CODES["WELCOME50"]["used_by"] == "user123"


def test_redeem_discount_code_already_used():
    # First redemption should succeed
    res1 = redeem_discount_code("user123", "WELCOME50")
    assert "Success" in res1

    # Second redemption should fail
    res2 = redeem_discount_code("buyer_bob", "WELCOME50")
    assert "Error" in res2
    assert "already been redeemed" in res2


def test_redeem_discount_code_invalid():
    res = redeem_discount_code("user123", "INVALID99")
    assert "Error" in res
    assert "invalid" in res


def test_redeem_discount_code_unregistered_user():
    res = redeem_discount_code("stranger_danger", "WELCOME50")
    assert "Error" in res
    assert "not a registered user ID" in res
