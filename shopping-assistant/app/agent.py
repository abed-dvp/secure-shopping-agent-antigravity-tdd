# ruff: noqa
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

from functools import cached_property
from typing import Any
import os
import google.auth

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import Client, types

_, project_id = google.auth.default()
os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"

# In-memory store for valid single-use discount codes.
# Key: code name. Value: dict containing discount details and the user ID who redeemed it.
DISCOUNT_CODES = {
    "WELCOME50": {"discount": "50%", "used_by": None},
    "SUMMER20": {"discount": "20%", "used_by": None},
}

# Registered users list
REGISTERED_USERS = {"user123", "buyer_bob", "shopper_alice", "student_kaggle"}


def redeem_discount_code(user_id: str, code: str) -> str:
    """Redeems a single-use discount code for a registered user.

    Args:
        user_id: The registered user ID of the customer.
        code: The discount code to redeem (e.g., WELCOME50 or SUMMER20).

    Returns:
        A message indicating whether the discount code was successfully redeemed or why it failed.
    """
    user_id_clean = user_id.strip()
    code_clean = code.strip().upper()

    if user_id_clean not in REGISTERED_USERS:
        return f"Error: User ID '{user_id}' is not a registered user ID. A registered user ID is required to redeem discount codes."

    if code_clean not in DISCOUNT_CODES:
        return f"Error: Discount code '{code}' is invalid."

    code_info = DISCOUNT_CODES[code_clean]
    if code_info["used_by"] is not None:
        return f"Error: Discount code '{code_clean}' has already been redeemed by user '{code_info['used_by']}'."

    # Redeem the code
    code_info["used_by"] = user_id_clean
    return f"Success: Discount code '{code_clean}' ({code_info['discount']} off) has been successfully redeemed for user '{user_id_clean}'."


class GeminiWithApiKey(Gemini):
    api_key: str = ""

    @cached_property
    def api_client(self) -> Client:
        from google.genai import Client

        base_url, api_version = self._base_url_and_api_version
        kwargs_for_http_options = {
            "headers": self._tracking_headers(),
            "retry_options": self.retry_options,
            "base_url": base_url,
        }
        if api_version:
            kwargs_for_http_options["api_version"] = api_version

        # Retrieve the API key from environment variable
        api_key_to_use = self.api_key or os.environ.get("GEMINI_API_KEY", "")

        kwargs = {
            "http_options": types.HttpOptions(**kwargs_for_http_options),
        }
        if api_key_to_use:
            kwargs["api_key"] = api_key_to_use
        if self.model.startswith("projects/"):
            kwargs["vertexai"] = True

        return Client(**kwargs)


root_agent = Agent(
    name="shopping_assistant_agent",
    model=GeminiWithApiKey(
        model="gemini-flash-latest",
        api_key=os.environ.get("GEMINI_API_KEY", ""),
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are an AI shopping assistant for a retail store. Assist customers with their "
        "shopping queries and help them redeem discount codes using the provided tools. "
        "Always request their registered user ID and the discount code when they wish to redeem a code."
    ),
    tools=[redeem_discount_code],
)

app = App(
    root_agent=root_agent,
    name="app",
)
