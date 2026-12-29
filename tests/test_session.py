import pathlib
import sys
import unittest

from _loader import load

_session = load("mf_session", "api/auth/session.py")
Session = _session.Session
session_from_dict = _session.session_from_dict
session_to_dict = _session.session_to_dict


class SessionTest(unittest.TestCase):
    def test_round_trip_and_redacted_repr(self):
        session = Session(
            user_id="1", c_user_id="2", service_token="secret-token",
            ssecurity="secret-key", region="de", created_at="2026-12-30T00:00:00Z",
            pass_token="secret-pass", device_id="dev",
        )
        clone = session_from_dict(session_to_dict(session))
        self.assertEqual(clone.region, "de")
        self.assertTrue(clone.can_renew())
        self.assertNotIn("secret-token", repr(session))
        self.assertNotIn("secret-pass", repr(session))

    def test_bad_dict_rejected(self):
        with self.assertRaises(ValueError):
            session_from_dict({"user_id": "1"})


if __name__ == "__main__":
    unittest.main()
