import base64
import json
import time
import unittest
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

from app.api.v1 import access
from app.api.v1.endpoints import account
from app.core.config import Settings, settings
from tests.test_accounts import API, Browsers


class GoogleTest(Browsers):
    def setUp(self):
        super().setUp()
        for name, value in (("google_client_id", "client"), ("google_client_secret", "hidden")):
            patcher = patch.object(settings, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.google_id = uuid4().hex

    def start(self, browser):
        response = browser.get(f"{API}/account/google")
        return {key: value[0] for key, value in parse_qs(urlsplit(response.headers["location"]).query).items()}

    def finish(self, browser, sent, state=None, ok=True, **claims):
        claims = {
            "iss": "https://accounts.google.com", "aud": "client", "exp": time.time() + 60, "nonce": sent["nonce"],
            "sub": self.google_id, "email": self.email, "email_verified": True, **claims,
        }
        body = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
        reply = Mock(ok=ok, status_code=200 if ok else 400, json=Mock(return_value={"id_token": f"x.{body}.x"}))
        with patch("app.infrastructure.google.requests.post", return_value=reply) as post:
            response = browser.get(f"{API}/account/google/callback", params={"code": "abc", "state": state or sent["state"]})
        return response.headers["location"], post

    def test_the_same_google_account_is_the_same_account_here(self):
        for browser in (self.phone, self.laptop):
            place, post = self.finish(browser, self.start(browser))
            self.assertEqual(place, "/welcome")
            self.assertEqual(browser.get(f"{API}/account").json(), {"email": self.email, "google": True})
        self.assertNotIn(post.call_args.kwargs["data"]["code_verifier"], str(self.start(self.phone)))
        session, _ = self.saved()
        self.assertEqual(self.post(self.phone, "/searches", sessions=[session]).status_code, 204)
        self.assertEqual(self.titles(self.laptop), [session])

    def test_a_token_that_does_not_fit_signs_nobody_in(self):
        for wrong in ({"iss": "https://evil.example"}, {"aud": "other"}, {"nonce": "x"}, {"exp": 1}, {"email_verified": False}, {"sub": ""}):
            place, _ = self.finish(self.phone, self.start(self.phone), **wrong)
            self.assertEqual(place, "/account?error=google_failed", wrong)
        self.assertEqual(self.finish(self.phone, self.start(self.phone), ok=False)[0], "/account?error=google_failed")
        self.assertNotIn(access.COOKIE, self.phone.cookies)

    def test_only_the_browser_that_started_can_finish(self):
        sent = self.start(self.phone)
        for browser, state in ((self.laptop, None), (self.phone, "é")):
            place, post = self.finish(browser, sent, state=state)
            self.assertEqual(place, "/account?error=google_failed")
            post.assert_not_called()

    def test_it_never_opens_an_account_that_has_a_password(self):
        self.sign_up(self.laptop)
        self.assertEqual(self.finish(self.phone, self.start(self.phone))[0], "/account?error=google_email_taken")
        self.assertIsNone(self.phone.get(f"{API}/account").json()["email"])

    def test_a_google_account_has_no_password_and_is_deleted_without_one(self):
        self.finish(self.phone, self.start(self.phone))
        self.assertEqual(self.post(self.laptop, "/sign-in", email=self.email, password="correct horse").status_code, 403)
        self.assertEqual(self.post(self.phone, "/delete").status_code, 204)
        self.assertEqual(self.finish(self.phone, self.start(self.phone))[0], "/welcome")

    def test_saying_no_at_google_is_not_an_error(self):
        response = self.phone.get(f"{API}/account/google/callback", params={"error": "access_denied"})
        self.assertEqual(response.headers["location"], "/account")

    def test_limits_are_shown_in_the_app(self):
        for quota in (account.per_visitor, account.new_accounts):
            with patch.object(quota, "limit", 0):
                self.assertEqual(self.finish(self.phone, self.start(self.phone))[0], "/account?error=too_many_tries")


class GoogleSettingsTest(unittest.TestCase):
    def test_half_a_key_stops_the_start(self):
        with self.assertRaises(ValueError):
            Settings(google_client_id="client", google_client_secret="")


class WithoutGoogleTest(Browsers):
    def test_it_is_not_offered_without_a_key(self):
        self.assertFalse(self.phone.get(f"{API}/health").json()["google_sign_in"])
        self.assertEqual(self.phone.get(f"{API}/account/google").status_code, 404)
