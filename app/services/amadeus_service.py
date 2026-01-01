import os
import time
import requests


class AmadeusClient:
    def __init__(self):
        self.api_key = os.getenv("AMADEUS_API_KEY")
        self.api_secret = os.getenv("AMADEUS_API_SECRET")
        env = os.getenv("AMADEUS_ENV", "test").lower()
        self.base_url = "https://test.api.amadeus.com" if env == "test" else "https://api.amadeus.com"

        if not self.api_key or not self.api_secret:
            raise RuntimeError("Missing AMADEUS_API_KEY or AMADEUS_API_SECRET in environment")

        self._token = None
        self._token_exp = 0

    def _get_token(self) -> str:
        if self._token and time.time() < self._token_exp:
            return self._token

        url = f"{self.base_url}/v1/security/oauth2/token"
        data = {
            "grant_type": "client_credentials",
            "client_id": self.api_key,
            "client_secret": self.api_secret,
        }

        resp = requests.post(url, data=data, timeout=20)
        resp.raise_for_status()
        payload = resp.json()

        self._token = payload["access_token"]
        self._token_exp = time.time() + int(payload.get("expires_in", 1800)) - 30
        return self._token

    def flight_offers_search(
        self,
        origin: str,
        destination: str,
        depart_date: str,
        return_date: str | None = None,
        adults: int = 1,
        max_results: int = 10,
    ):
        token = self._get_token()
        url = f"{self.base_url}/v2/shopping/flight-offers"

        params = {
            "originLocationCode": origin,
            "destinationLocationCode": destination,
            "departureDate": depart_date,
            "adults": adults,
            "max": max_results,
        }
        if return_date:
            params["returnDate"] = return_date

        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(url, params=params, headers=headers, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def airline_code_lookup(self, airline_codes: list[str]) -> dict[str, str]:
        """
        Lookup airline names by IATA/ICAO codes using Amadeus reference data.
        Returns: {"F9": "FRONTIER AIRLINES", ...}
        """
        # de-dupe + drop empties
        airline_codes = [c for c in {*(airline_codes or [])} if c]
        if not airline_codes:
            return {}

        token = self._get_token()
        url = f"{self.base_url}/v1/reference-data/airlines"
        params = {"airlineCodes": ",".join(airline_codes)}
        headers = {"Authorization": f"Bearer {token}"}

        resp = requests.get(url, params=params, headers=headers, timeout=30)
        resp.raise_for_status()
        payload = resp.json()

        result: dict[str, str] = {}
        for item in payload.get("data", []):
            code = item.get("iataCode") or item.get("icaoCode")
            name = item.get("businessName") or item.get("commonName") or item.get("name")
            if code and name:
                result[code] = name.upper()
        return result
