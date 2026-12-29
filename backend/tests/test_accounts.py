import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

import main
from app.api.v1 import access
from app.api.v1.endpoints import account
from app.core.database import get_db
from app.infrastructure import conversations
from tests.helpers import offer, searched

PASSWORD = "correct horse"
API = "/api/v1"


class Browsers(unittest.TestCase):
    def setUp(self):
        for quota in (access.per_minute, account.per_visitor, account.per_email):
            patcher = patch.object(quota, "limit", 1000)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.email = f"{uuid4().hex}@example.com"
        self.phone, self.laptop = self.browser(), self.browser()

    def browser(self):
        return TestClient(main.app, base_url="https://testserver", follow_redirects=False)

    def post(self, browser, path, **body):
        return browser.post(f"{API}/account{path}", json=body)

    def sign_up(self, browser, sessions=()):
        response = self.post(browser, "", email=self.email, password=PASSWORD, sessions=list(sessions))
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    def saved(self, *offers):
        session = str(uuid4())
        return session, conversations.save(session, searched(*(offers or [offer("Band", "$74.99")])))

    def titles(self, browser):
        return [s["id"] for s in browser.get(f"{API}/history").json()]


class AccountsTest(Browsers):
    def test_searches_made_before_signing_up_follow_to_another_device(self):
        session, _ = self.saved()
        self.sign_up(self.phone, [session])
        # The email is the same one, however it is typed.
        self.assertEqual(self.post(self.laptop, "/sign-in", email=f" {self.email.upper()} ", password=PASSWORD).status_code, 200)
        self.assertEqual(self.titles(self.laptop), [session])
        self.assertEqual(self.laptop.get(f"{API}/account").json(), {"email": self.email})

    def test_the_cookie_cannot_be_read_by_scripts_or_sent_from_other_sites(self):
        response = self.post(self.phone, "", email=self.email, password=PASSWORD)
        cookie = response.headers["set-cookie"].lower()
        for part in ("__host-buybuddy=", "httponly", "secure", "samesite=strict", "path=/"):
            self.assertIn(part, cookie)

    def test_a_form_on_another_site_cannot_use_the_api(self):
        body = f'{{"email": "{self.email}", "password": "{PASSWORD}"}}'
        response = self.phone.post(f"{API}/account", content=body, headers={"content-type": "text/plain"})
        self.assertEqual(response.status_code, 422)
        self.assertNotIn("access-control-allow-origin", self.phone.get(f"{API}/account", headers={"origin": "https://evil.example"}).headers)

    def test_private_answers_are_never_cached(self):
        for path in ("/account", "/health"):
            self.assertEqual(self.phone.get(f"{API}{path}").headers.get("cache-control"), "no-store")

    def test_nothing_secret_is_stored_readable(self):
        code = self.sign_up(self.phone)["recovery_code"]
        token = self.phone.cookies[access.COOKIE]
        with get_db() as conn:
            stored = " ".join(str(tuple(row)) for table in ("users", "logins") for row in conn.execute(f"SELECT * FROM {table}"))
        for secret in (PASSWORD, code, token):
            self.assertNotIn(secret, stored)

    def test_an_owned_search_is_closed_to_everyone_else(self):
        session, turn = self.saved()
        self.sign_up(self.phone, [session])
        self.email = f"{uuid4().hex}@example.com"
        self.sign_up(self.laptop, [session])  # knowing the id does not take it over
        for other in (self.laptop, self.browser()):
            for method, path in (("GET", ""), ("PATCH", "?title=x"), ("DELETE", ""), ("POST", "/share")):
                self.assertEqual(other.request(method, f"{API}/history/{session}{path}").status_code, 404, (method, path))
            self.assertEqual(other.get(f"{API}/go/{session}/{turn}/0").status_code, 404)
            self.assertEqual(other.post(f"{API}/chat", json={"message": "hi there", "session_id": session}).status_code, 404)
            self.assertNotIn(session, str(other.get(f"{API}/history", params={"ids": session}).json()))
        self.assertEqual(len(self.phone.get(f"{API}/history/{session}").json()), 1)

    def test_a_wrong_password_and_an_unknown_email_look_the_same(self):
        self.sign_up(self.phone)
        wrong = self.post(self.laptop, "/sign-in", email=self.email, password="not this one")
        unknown = self.post(self.laptop, "/sign-in", email="nobody@example.com", password="not this one")
        self.assertEqual((wrong.status_code, wrong.json()), (unknown.status_code, unknown.json()))
        self.assertEqual(wrong.json()["detail"], "wrong_sign_in")
        self.assertEqual(self.laptop.get(f"{API}/account").json(), {"email": None})

    def test_an_email_has_one_account_and_input_is_checked(self):
        self.sign_up(self.phone)
        again = self.post(self.laptop, "", email=self.email, password=PASSWORD)
        self.assertEqual((again.status_code, again.json()["detail"]), (409, "email_taken"))
        for bad in ({"email": "nope", "password": PASSWORD}, {"email": self.email, "password": "short"}):
            self.assertEqual(self.post(self.laptop, "", **bad).status_code, 422)

    def test_the_recovery_code_works_once_and_signs_out_other_devices(self):
        code = self.sign_up(self.phone)["recovery_code"]
        done = self.post(self.laptop, "/recover", email=self.email, code=f" {code.upper()} ", password="a new password")
        self.assertEqual(done.status_code, 200)
        self.assertNotEqual(done.json()["recovery_code"], code)
        self.assertEqual(self.phone.get(f"{API}/account").json(), {"email": None})
        self.assertEqual(self.post(self.phone, "/recover", email=self.email, code=code, password="stolen password").status_code, 403)
        self.assertEqual(self.post(self.phone, "/sign-in", email=self.email, password="a new password").status_code, 200)

    def test_changing_the_password_needs_the_old_one_and_signs_out_other_devices(self):
        self.sign_up(self.phone)
        self.post(self.laptop, "/sign-in", email=self.email, password=PASSWORD)
        self.assertEqual(self.post(self.phone, "/password", password="wrong", new_password="a new password").status_code, 403)
        self.assertEqual(self.post(self.phone, "/password", password=PASSWORD, new_password="a new password").status_code, 204)
        self.assertEqual(self.phone.get(f"{API}/account").json(), {"email": self.email})
        self.assertEqual(self.laptop.get(f"{API}/account").json(), {"email": None})

    def test_signing_out_ends_the_login_on_the_server_too(self):
        self.sign_up(self.phone)
        token = self.phone.cookies[access.COOKIE]
        self.assertEqual(self.post(self.phone, "/sign-out").status_code, 204)
        self.assertNotIn(access.COOKIE, self.phone.cookies)
        self.assertEqual(self.browser().get(f"{API}/account", headers={"cookie": f"{access.COOKIE}={token}"}).json(), {"email": None})

    def test_an_expired_login_is_over(self):
        self.sign_up(self.phone)
        with get_db() as conn:
            conn.execute("UPDATE logins SET expires_at = datetime('now', '-1 minute')")
        self.assertEqual(self.phone.get(f"{API}/account").json(), {"email": None})

    def test_deleting_the_account_removes_everything_of_it_and_nothing_else(self):
        mine, _ = self.saved()
        other, _ = self.saved()
        self.sign_up(self.phone, [mine])
        link = self.phone.post(f"{API}/history/{mine}/share").json()["id"]
        self.assertEqual(self.post(self.phone, "/delete", password="wrong").status_code, 403)
        self.assertEqual(self.post(self.phone, "/delete", password=PASSWORD).status_code, 204)
        self.assertEqual(conversations.turns(mine), [])
        self.assertEqual(self.browser().get(f"{API}/shared/{link}").status_code, 404)
        self.assertEqual(len(conversations.turns(other)), 1)
        self.assertEqual(self.post(self.phone, "/sign-in", email=self.email, password=PASSWORD).status_code, 403)

    def test_account_actions_need_a_login(self):
        for path, body in (("/password", {"password": "x", "new_password": PASSWORD}), ("/delete", {"password": "x"})):
            self.assertEqual(self.post(self.phone, path, **body).status_code, 401)

    def test_guessing_is_limited_per_visitor_and_per_email(self):
        for quota in (account.per_visitor, account.per_email, account.new_accounts):
            with patch.object(quota, "limit", 0):
                path = "" if quota is account.new_accounts else "/sign-in"
                response = self.post(self.phone, path, email=self.email, password=PASSWORD)
                self.assertEqual((response.status_code, response.json()["detail"]), (429, "too_many_tries"))


class SharingTest(Browsers):
    def test_a_shared_link_shows_the_search_as_it_was_and_hides_its_id(self):
        session, _ = self.saved(offer("Band", "$74.99"))
        link = self.phone.post(f"{API}/history/{session}/share").json()["id"]
        self.assertEqual(self.phone.post(f"{API}/history/{session}/share").json()["id"], link)
        conversations.save(session, searched(offer("Later", "$10")))
        shared = self.laptop.get(f"{API}/shared/{link}")
        self.assertEqual([p["name"] for turn in shared.json() for p in turn["products"]], ["Band"])
        self.assertNotIn(session, shared.text)
        go = shared.json()[0]["products"][0]["link"]
        with patch("app.api.v1.endpoints.offers.shop_page", return_value="https://shop.example/band"):
            self.assertEqual(self.laptop.get(go).headers["location"], "https://shop.example/band")

    def test_a_shared_link_ends_with_the_search(self):
        session, _ = self.saved()
        link = self.phone.post(f"{API}/history/{session}/share").json()["id"]
        self.phone.delete(f"{API}/history/{session}")
        self.assertEqual(self.laptop.get(f"{API}/shared/{link}").status_code, 404)
        self.assertEqual(self.phone.post(f"{API}/history/{session}/share").status_code, 404)
