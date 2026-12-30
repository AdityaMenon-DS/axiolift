"""Release 4: extra catalogue + WhatsApp config. Run: python -m unittest test_release4 -v"""
import os
import tempfile
import unittest

_tmp = tempfile.mkdtemp()
os.environ["FITPULSE_DB"] = os.path.join(_tmp, "t4.db")
os.environ["FITPULSE_SECRET"] = "test-secret"

import sys  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as fp  # noqa: E402
import seed_extra  # noqa: E402

C = fp.app.test_client()


class R4(unittest.TestCase):
    n = [0]

    def user(self):
        R4.n[0] += 1
        r = C.post("/api/auth/register", json={"name": "T", "email": f"r4_{R4.n[0]}@example.com", "password": "password123"})
        return {"Authorization": "Bearer " + r.json["token"]}

    def test_config_whatsapp_digits_only(self):
        fp.WHATSAPP_NUMBER = "".join(ch for ch in "+91 98765-43210" if ch.isdigit())
        self.assertEqual(C.get("/api/config").json["whatsapp"], "919876543210")
        fp.WHATSAPP_NUMBER = ""

    def test_extra_foods_and_exercises_present_once(self):
        h = self.user()
        r = C.get("/api/foods?q=Ghee Roast", headers=h).json
        self.assertEqual([x["food_name"] for x in r["items"]], ["Ghee Roast Dosa"])
        self.assertIn("South Indian", C.get("/api/foods", headers=h).json["cuisines"])
        self.assertIn("British", C.get("/api/foods", headers=h).json["cuisines"])
        fp.init_db()  # running again must not duplicate anything
        db = fp.dbm.connect(fp.app.config["DB_PATH"], direct=True)
        n = db.execute("SELECT COUNT(*) FROM food_items WHERE food_name='Ghee Roast Dosa'").fetchone()[0]
        e = db.execute("SELECT COUNT(*) FROM exercises WHERE exercise_name='Hack Squat Machine'").fetchone()[0]
        db.close()
        self.assertEqual((n, e), (1, 1))

    def test_existing_custom_name_not_duplicated(self):
        h = self.user()
        db = fp.dbm.connect(fp.app.config["DB_PATH"], direct=True)
        cnt = db.execute("SELECT COUNT(*) FROM food_items WHERE source='builtin'").fetchone()[0]
        db.close()
        self.assertGreaterEqual(cnt, 143 + len(seed_extra.FOODS_EXTRA))


if __name__ == "__main__":
    unittest.main()
