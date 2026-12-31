"""Release 5: Menon split, simple sign-up, first-run guide, demo videos, photo estimate. Run: python -m unittest test_release5 -v"""
import base64
import os
import tempfile
import unittest
from datetime import date

_tmp = tempfile.mkdtemp()
os.environ["FITPULSE_DB"] = os.path.join(_tmp, "t5.db")
os.environ["FITPULSE_SECRET"] = "test-secret"

import sys  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as fp  # noqa: E402

C = fp.app.test_client()
N = [0]
JPEG = "data:image/jpeg;base64," + base64.b64encode(b"\xff\xd8\xff\xe0" + b"0" * 200).decode()


def signup(**extra):
    N[0] += 1
    r = C.post("/api/auth/register", json={"email": f"r5_{N[0]}@example.com", "password": "password123", **extra})
    assert r.status_code == 201, r.json
    return {"Authorization": "Bearer " + r.json["token"]}, r.json


class R5(unittest.TestCase):
    def test_register_needs_only_email_and_password(self):
        h, r = signup()
        self.assertTrue(r["user"]["name"])
        self.assertFalse(r["user"]["onboarded"])
        self.assertEqual(r["user"]["calorie_target"], 2200)
        bad = C.post("/api/auth/register", json={"email": "nope", "password": "password123"})
        self.assertEqual(bad.status_code, 400)

    def test_onboarding_flag_and_targets(self):
        h, _ = signup()
        u = C.put("/api/me", json={"name": "Menon", "weight_unit": "kg", "creatine_opt": True, "creatine_dose_g": 3, "caffeine_limit_mg": 300,
                                    "calorie_target": 2600, "onboarded": True}, headers=h).json
        self.assertTrue(u["onboarded"])
        self.assertEqual((u["name"], u["calorie_target"]), ("Menon", 2600))
        self.assertTrue(C.get("/api/me", headers=h).json["onboarded"])

    def test_menon_split_can_be_added_back(self):
        h, _ = signup()
        routines = C.get("/api/routines", headers=h).json
        self.assertEqual(len(routines), 3)
        for r in routines:
            C.delete(f"/api/routines/{r['routine_id']}", headers=h)
        self.assertEqual(C.get("/api/routines", headers=h).json, [])
        r = C.post("/api/routines/from-template", json={"split": "menon"}, headers=h)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(len(r.json["created"]), 3)
        again = C.post("/api/routines/from-template", json={"split": "menon"}, headers=h)
        self.assertEqual(again.status_code, 400)  # nothing duplicated
        names = [x["routine_name"] for x in C.get("/api/routines", headers=h).json]
        self.assertEqual(sorted(names), sorted(n for n, _ in fp.seed_data.STARTERS))
        pick = C.post("/api/routines/from-template", json={"split": "menon", "days": [fp.seed_data.STARTERS[0][0]]}, headers=h)
        self.assertEqual(pick.status_code, 400)

    def test_custom_exercise_gets_demo_video(self):
        h, _ = signup()
        fp.find_demo_video = lambda name, equip="": "dQw4w9WgXcQ"
        r = C.post("/api/exercises", json={"exercise_name": "Cable Z Press", "muscle_group": "Shoulders", "equipment": "Cable"}, headers=h)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json["video_id"], "dQw4w9WgXcQ")
        items = C.get("/api/exercises?q=Cable Z", headers=h).json["items"]
        self.assertEqual(items[0]["video_id"], "dQw4w9WgXcQ")

    def test_backfill_video_for_old_custom_exercise(self):
        h, _ = signup()
        fp.find_demo_video = lambda name, equip="": None
        eid = C.post("/api/exercises", json={"exercise_name": "Old Custom Move", "muscle_group": "Back", "equipment": "Cable"}, headers=h).json["exercise_id"]
        first = C.post(f"/api/exercises/{eid}/find-video", json={}, headers=h).json
        self.assertTrue(first.get("checked"))  # already looked a moment ago, so no repeat lookup
        db = fp.dbm.connect(fp.app.config["DB_PATH"], direct=True)
        db.execute("UPDATE exercises SET video_checked=NULL WHERE exercise_id=?", (eid,))
        db.commit(); db.close()
        fp.find_demo_video = lambda name, equip="": "abcdefghijk"
        self.assertEqual(C.post(f"/api/exercises/{eid}/find-video", json={}, headers=h).json["video_id"], "abcdefghijk")
        self.assertEqual(C.post("/api/exercises/999999/find-video", json={}, headers=h).status_code, 404)

    def test_photo_estimate_and_log(self):
        h, _ = signup()
        self.assertEqual(C.post("/api/food-photo/estimate", json={"image": JPEG}, headers=h).status_code, 503)  # not configured
        fp.GEMINI_API_KEY = "test"
        calls = []

        def fake(media, b64, context):
            calls.append(context)
            return {"dish_name": "Dal and rice", "items": [{"name": "Rice", "grams": "200", "calories": 260, "protein": 5, "carbs": 57, "fat": 0.5},
                                                           {"name": "Dal", "grams": 150, "calories": 180, "protein": 9, "carbs": 22, "fat": 6}],
                    "questions": [] if context else ["How much ghee was used?"], "confidence": "medium", "note": ""}
        fp.call_vision = fake
        try:
            self.assertTrue(C.get("/api/config").json["photo_ai"])
            r = C.post("/api/food-photo/estimate", json={"image": JPEG}, headers=h)
            self.assertEqual(r.status_code, 200, r.json)
            self.assertEqual(r.json["questions"], ["How much ghee was used?"])
            self.assertEqual(r.json["items"][0]["grams"], 200.0)
            r2 = C.post("/api/food-photo/estimate", json={"image": JPEG, "context": "1 tsp ghee"}, headers=h)
            self.assertEqual(r2.json["questions"], [])
            self.assertEqual(calls[-1], "1 tsp ghee")
            self.assertEqual(r2.json["remaining"], fp.PHOTO_PER_DAY - 2)
            bad = C.post("/api/food-photo/estimate", json={"image": "data:image/gif;base64," + base64.b64encode(b"GIF89a....").decode()}, headers=h)
            self.assertEqual(bad.status_code, 400)
            self.assertEqual(C.post("/api/food-photo/estimate", json={"image": "nonsense"}, headers=h).status_code, 400)
            log = C.post("/api/food-photo/log", json={"name": "Dal and rice", "serving": "350 g (photo estimate)", "calories": 440, "protein": 14, "carbs": 79, "fat": 6.5,
                                                       "meal_type": "lunch", "log_date": date.today().isoformat()}, headers=h)
            self.assertEqual(log.status_code, 201)
            day = C.get("/api/food-logs?date=" + date.today().isoformat(), headers=h).json
            self.assertEqual(day["totals"]["calories"], 440)
            self.assertEqual(day["meals"]["lunch"][0]["food_name"], "Photo: Dal and rice")
            # photo meals stay private and out of search
            self.assertEqual(C.get("/api/foods?q=Photo: Dal", headers=h).json["items"], [])
            h2, _ = signup()
            self.assertEqual(C.get("/api/foods?q=Photo%3A%20Dal", headers=h2).json["items"], [])
            self.assertEqual(C.post("/api/food-photo/log", json={"name": "x", "calories": 0, "meal_type": "lunch"}, headers=h).status_code, 400)
        finally:
            fp.GEMINI_API_KEY = ""

    def test_gemini_reply_is_parsed(self):
        import io
        import json as j
        import urllib.request
        fp.GEMINI_API_KEY = "test"
        seen = {}

        class Resp(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return False

        def fake_open(req, timeout=0):
            seen["url"], seen["key"] = req.full_url, req.get_header("X-goog-api-key")
            seen["body"] = j.loads(req.data)
            reply = {"dish_name": "Dosa", "items": [{"name": "Dosa", "grams": 120, "calories": 200, "protein": 4, "carbs": 30, "fat": 7}], "questions": [], "confidence": "high", "note": ""}
            return Resp(j.dumps({"candidates": [{"content": {"parts": [{"text": j.dumps(reply)}]}}]}).encode())
        orig = urllib.request.urlopen
        urllib.request.urlopen = fake_open
        try:
            out = fp.call_vision("image/jpeg", "QUJD", "no sambar")
        finally:
            urllib.request.urlopen = orig
            fp.GEMINI_API_KEY = ""
        self.assertEqual(out["dish_name"], "Dosa")
        self.assertIn("generateContent", seen["url"])
        self.assertEqual(seen["key"], "test")
        self.assertIn("no sambar", seen["body"]["contents"][0]["parts"][1]["text"])

    def test_video_backfill_for_builtin_exercises(self):
        h, _ = signup()
        db = fp.dbm.connect(fp.app.config["DB_PATH"], direct=True)
        db.execute("UPDATE exercises SET video_id=NULL, video_checked=NULL WHERE exercise_name='Pallof Press'")
        db.commit(); db.close()
        looked = []
        fp.find_demo_video = lambda name, equip="": (looked.append(name), "abcdefghijk")[1]
        for _ in range(30):  # three lookups per call, until nothing is waiting
            r = C.post("/api/exercises/backfill-videos", json={}, headers=h).json
            if not r["waiting"]:
                break
        self.assertIn("Pallof Press", looked)
        got = {e["exercise_name"]: e["video_id"] for e in C.get("/api/exercises", headers=h).json["items"]}
        self.assertEqual(got["Pallof Press"], "abcdefghijk")
        n = len(looked)
        C.post("/api/exercises/backfill-videos", json={}, headers=h)
        self.assertEqual(len(looked), n)  # nothing is looked up twice within 3 days

    def test_photo_daily_limit(self):
        h, _ = signup()
        fp.GEMINI_API_KEY = "test"
        fp.call_vision = lambda m, b, c: {"dish_name": "x", "items": [], "questions": [], "confidence": "low", "note": "no food"}
        try:
            for _ in range(fp.PHOTO_PER_DAY):
                self.assertEqual(C.post("/api/food-photo/estimate", json={"image": JPEG}, headers=h).status_code, 200)
            self.assertEqual(C.post("/api/food-photo/estimate", json={"image": JPEG}, headers=h).status_code, 429)
        finally:
            fp.GEMINI_API_KEY = ""


if __name__ == "__main__":
    unittest.main()


class R6(unittest.TestCase):
    def test_exact_reps_per_set(self):
        h, _ = signup()
        rs = C.get("/api/routines", headers=h).json
        sh = next(r for r in rs if r["routine_name"] == "Menon (Shoulders & Squats)")
        lat = next(e for e in sh["exercises"] if e["exercise_name"] == "Lateral Raise")
        self.assertEqual(lat["target_plan"], "12,16,24,24")
        self.assertEqual(lat["target_sets"], 4)
        dips = next(e for r in rs if r["routine_name"] == "Menon (Chest & Triceps)" for e in r["exercises"] if e["exercise_name"] == "Dips")
        self.assertEqual(dips["target_plan"], "15,15,5")
        # saving a routine keeps / validates the plan
        eid = lat["exercise_id"]
        r = C.post("/api/routines", json={"routine_name": "x", "exercises": [{"exercise_id": eid, "target_plan": "10, 8 ,x,6"}]}, headers=h)
        self.assertEqual(r.json["exercises"][0]["target_plan"], "10,8,6")
        self.assertEqual(r.json["exercises"][0]["target_sets"], 3)


class R7(unittest.TestCase):
    def test_switch_email_to_google(self):
        h, r = signup()
        h2, _ = signup()
        old = fp.verify_google_credential
        fp.GOOGLE_CLIENT_ID = "cid"
        try:
            fp.verify_google_credential = lambda c: {"email": "New.Google@Example.com", "email_verified": "true"}
            C.post("/api/routines", json={"routine_name": "keepme", "exercises": []}, headers=h)
            out = C.post("/api/me/switch-to-google", json={"credential": "x"}, headers=h)
            self.assertEqual(out.status_code, 200, out.json)
            self.assertEqual(out.json["user"]["email"], "new.google@example.com")
            self.assertTrue(any(x["routine_name"] == "keepme" for x in C.get("/api/routines", headers=h).json))
            # google login now reaches the same account
            lg = C.post("/api/auth/google", json={"credential": "x"})
            self.assertEqual(lg.json["user"]["user_id"], r["user"]["user_id"])
            # a second user can't take an email that is already used
            self.assertEqual(C.post("/api/me/switch-to-google", json={"credential": "x"}, headers=h2).status_code, 409)
        finally:
            fp.verify_google_credential = old
            fp.GOOGLE_CLIENT_ID = ""


class R8(unittest.TestCase):
    def test_insights(self):
        h, _ = signup()
        C.put("/api/me", json={"creatine_opt": True}, headers=h)
        C.post("/api/water", json={"amount_ml": 500}, headers=h)
        C.post("/api/creatine", json={"taken": True}, headers=h)
        C.post("/api/caffeine", json={"amount_mg": 95, "source": "Coffee"}, headers=h)
        f = C.get("/api/foods?q=rice", headers=h).json
        fid = (f["items"] if isinstance(f, dict) else f)[0]["food_id"]
        C.post("/api/food-logs", json={"food_id": fid, "meal_type": "lunch", "servings": 2}, headers=h)
        r = C.get("/api/insights?days=7", headers=h)
        self.assertEqual(r.status_code, 200, r.json)
        d = r.json
        self.assertEqual(len(d["days"]), 7)
        today = d["days"][-1]
        self.assertEqual(today["water_ml"], 500)
        self.assertGreater(today["creatine_g"], 0)
        self.assertEqual(today["caffeine_mg"], 95)
        self.assertGreater(today["calories"], 0)
        self.assertEqual(d["summary"]["creatine_streak"], 1)
        self.assertEqual(d["summary"]["food_days"], 1)
        self.assertEqual(C.get("/api/insights?days=500", headers=h).json["days"].__len__(), 120)
