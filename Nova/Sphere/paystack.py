import requests
from django.conf import settings


class Paystack:

    BASE_URL = "https://api.paystack.co"

    @staticmethod
    def headers():
        return {
            "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
            "Content-Type": "application/json",
        }

    @staticmethod
    def initialize_payment(email, amount, reference=None):
        """
        Initialize a Paystack transaction.
        Amount should be in KES.
        """

        url = f"{Paystack.BASE_URL}/transaction/initialize"

        payload = {
            "email": email,
            "amount": int(float(amount) * 100),  # Convert to the smallest currency unit
            "currency": "KES",
            "callback_url": settings.PAYSTACK_CALLBACK_URL,
        }

        if reference:
            payload["reference"] = reference

        response = requests.post(
            url,
            json=payload,
            headers=Paystack.headers(),
            timeout=30
        )

        return response.json()

    @staticmethod
    def verify_payment(reference):
        """
        Verify a completed Paystack transaction.
        """

        url = f"{Paystack.BASE_URL}/transaction/verify/{reference}"

        response = requests.get(
            url,
            headers=Paystack.headers(),
            timeout=30
        )

        return response.json()