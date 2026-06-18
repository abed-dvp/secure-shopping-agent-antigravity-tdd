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
def reset_discount_state():
    """Resets the in-memory discount code states before each test run."""
    for code in DISCOUNT_CODES:
        DISCOUNT_CODES[code]["used_by"] = None
    yield


def test_redeem_discount_success():
    """Asserts that a registered user can successfully redeem a valid code."""
    res = redeem_discount_code("user123", "WELCOME50")
    assert "Success" in res
    assert "WELCOME50" in res
    assert "50% off" in res
    assert DISCOUNT_CODES["WELCOME50"]["used_by"] == "user123"


def test_redeem_discount_unregistered_user():
    """Asserts that an unregistered user is blocked from redeeming any discount codes."""
    res = redeem_discount_code("unregistered_bob", "WELCOME50")
    assert "Error" in res
    assert "not a registered user ID" in res
    assert DISCOUNT_CODES["WELCOME50"]["used_by"] is None


def test_redeem_discount_invalid_code():
    """Asserts that an invalid discount code returns an error and is blocked."""
    res = redeem_discount_code("user123", "INVALID99")
    assert "Error" in res
    assert "invalid" in res


def test_redeem_discount_single_use_restriction():
    """Asserts that a discount code can only be redeemed once (single-use boundary)."""
    # First redemption should succeed
    res1 = redeem_discount_code("user123", "WELCOME50")
    assert "Success" in res1

    # Second redemption by any user should fail
    res2 = redeem_discount_code("buyer_bob", "WELCOME50")
    assert "Error" in res2
    assert "already been redeemed" in res2


def test_redeem_discount_case_insensitivity_and_whitespace():
    """Asserts that discount code validation is case-insensitive and trims whitespace."""
    res = redeem_discount_code("  user123  ", " welcome50 ")
    assert "Success" in res
    assert "WELCOME50" in res
    assert DISCOUNT_CODES["WELCOME50"]["used_by"] == "user123"
