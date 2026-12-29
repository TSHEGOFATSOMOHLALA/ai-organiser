import json
import os
import tempfile
import unittest
from unittest.mock import patch

os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
from fastapi.testclient import TestClient

import ai
from main import app

NOTES = "Thabo will send the quote. Someone should update the docs."
REPLY = json.dumps({"summary": "s", "actions": [
    {"task": "Send quote", "owner": "Thabo", "due": "not a date", "priority": "urgent",
     "evidence": "Thabo will send the quote"},
    {"task": "Invented", "evidence": "never said"}]})


class AppTests(unittest.TestCase):
    def test_clean_checks_the_model(self):
        first, second = ai.clean(REPLY, NOTES)["actions"]
        self.assertIsNone(first["due"])
        self.assertEqual(first["priority"], "medium")
        self.assertTrue(first["verified"])
        self.assertFalse(second["verified"])

    def test_save_list_and_tick(self):
        client = TestClient(app)
        with patch("ai.ask_model", return_value=REPLY):
            self.assertEqual(client.post("/api/notes", json={"text": NOTES}).status_code, 200)
        first = client.get("/api/actions").json()[0]
        client.patch(f"/api/actions/{first['id']}", json={"done": True})
        self.assertTrue(client.get("/api/actions").json()[-1]["done"])

    def test_duplicates_and_delete(self):
        client = TestClient(app)
        with patch("ai.ask_model", return_value=REPLY):
            client.post("/api/notes", json={"text": NOTES})
            before = client.get("/api/actions").json()
            again = client.post("/api/notes", json={"text": NOTES}).json()
        self.assertEqual(again["skipped"], 2)
        self.assertEqual(len(client.get("/api/actions").json()), len(before))
        self.assertEqual(client.delete(f"/api/actions/{before[0]['id']}").status_code, 200)
        self.assertEqual(len(client.get("/api/actions").json()), len(before) - 1)

    def test_bad_ai_reply(self):
        with patch("ai.ask_model", return_value="oops"):
            r = TestClient(app).post("/api/notes", json={"text": NOTES})
        self.assertEqual(r.status_code, 502)


if __name__ == "__main__":
    unittest.main()
