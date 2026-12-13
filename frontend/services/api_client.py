import os

import requests


class APIClient:
    def __init__(self, base_url=None):
        self.base_url = (base_url or os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000")).rstrip("/")
        self.token = None
        self.timeout = 60

    def _headers(self):
        if not self.token:
            return {}
        return {"Authorization": f"Bearer {self.token}"}

    def register(self, email, password):
        response = requests.post(
            f"{self.base_url}/api/auth/register",
            json={"email": email, "password": password},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def login(self, email, password):
        response = requests.post(
            f"{self.base_url}/api/auth/login",
            json={"email": email, "password": password},
            timeout=self.timeout,
        )
        response.raise_for_status()
        data = response.json()
        self.token = data["access_token"]
        return data

    def ask(self, query, conversation_id=None, top_k=5, specification_id=None):
        payload = {"query": query, "top_k": top_k}
        if conversation_id is not None:
            payload["conversation_id"] = conversation_id
        if specification_id is not None:
            payload["specification_id"] = specification_id

        response = requests.post(
            f"{self.base_url}/api/ask",
            json=payload,
            headers=self._headers(),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def run_agent(self, query, method="", conversation_id=None):
        payload = {"query": query, "method": method}
        if conversation_id is not None:
            payload["conversation_id"] = conversation_id

        response = requests.post(
            f"{self.base_url}/api/agent",
            json=payload,
            headers=self._headers(),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def get_endpoints(self):
        response = requests.get(
            f"{self.base_url}/api/endpoints",
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def get_conversations(self):
        response = requests.get(
            f"{self.base_url}/api/conversations",
            headers=self._headers(),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def get_messages(self, conversation_id):
        response = requests.get(
            f"{self.base_url}/api/conversations/{conversation_id}/messages",
            headers=self._headers(),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()


    def upload_specification(self, uploaded_file):
        response = requests.post(
            f"{self.base_url}/api/specifications/upload",
            files={
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type or "application/octet-stream",
                )
            },
            headers=self._headers(),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def get_specifications(self):
        response = requests.get(
            f"{self.base_url}/api/specifications",
            headers=self._headers(),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def logout(self):
        self.token = None
