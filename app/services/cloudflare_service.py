import os

import requests
from dotenv import load_dotenv

load_dotenv()


class CloudflareConfigurationError(RuntimeError):
    pass


def run_cloudflare_model(model: str, inputs: dict) -> dict:
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")
    if not account_id or not api_token:
        raise CloudflareConfigurationError(
            "CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN must be configured."
        )

    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}"
    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {api_token}"},
        json=inputs,
        timeout=120,
    )
    response.raise_for_status()
    payload = response.json()
    if not payload.get("success"):
        raise RuntimeError("Cloudflare Workers AI did not accept the request.")

    result = payload.get("result")
    if not isinstance(result, dict):
        raise RuntimeError("Cloudflare Workers AI returned an invalid response.")
    return result
