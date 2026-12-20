import unittest
from fastapi.testclient import TestClient
from app import app, route

CASES = [
    ("Please track my order", "delivery"),
    ("My parcel delivery is delayed", "delivery"),
    ("Can you send the tracking number?", "delivery"),
    ("What is the price of a scarf?", "sales"),
    ("Are those scarves in stock?", "sales"),
    ("Please give me a bulk discount", "sales"),
    ("Can you refund this?", "returns"),
    ("I want to exchange this product", "returns"),
    ("I got a damaged item", "returns"),
    ("Can I return this and buy another?", "human_review"),
    ("My delivery is late and I want a refund", "human_review"),
    ("Please update my email address", "human_review"),
    ("Good morning", "human_review"),
    ("I don't want a refund", "human_review"),
]


class Tests(unittest.TestCase):
    def test_examples(self):
        for message, expected in CASES:
            with self.subTest(message=message):
                result = route(message)
                self.assertEqual(result["queue"], expected)
                self.assertTrue(result["requires_approval"])
                self.assertEqual(result["draft"] is None, expected == "human_review")

    def test_api(self):
        with TestClient(app) as client:
            for bad in [" ", "a" * 1001, None]:
                self.assertEqual(client.post("/enquiries", json={"message": bad}).status_code, 422)
            self.assertEqual(client.post("/enquiries", json={"message": "Where is my order?"}).json()["queue"], "delivery")
