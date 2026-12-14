import sys
import requests

BASE = "http://127.0.0.1:8000"          # where your server is running
passed = 0
failed = 0


def check(name, response, expected_status, test=None):
    """PASS if the status code is the expected one and, when a test is given,
    the test says True for the reply body (the reply, turned into Python data)."""
    global passed, failed
    ok = response.status_code == expected_status
    if ok and test is not None:
        try:
            ok = test(response.json())
        except Exception:
            ok = False
    if ok:
        passed = passed + 1
        print("PASS  " + name)
    else:
        failed = failed + 1
        print("FAIL  " + name + "  (got " + str(response.status_code) +
              ", expected " + str(expected_status) + ")  " + response.text[:100])


# Starter club from data.json and pass.json
CLUB = "zense"
PASS = "BrightZense4821"
WRONG_PASS = "WrongPass@123"

# Temporary club for club create/update/delete checks
TEMP_CLUB = "testclub"
TEMP_PASS = "TestClub@123"
RENAMED_CLUB = "testclub2"
RENAMED_PASS = "TestClub@456"

# Temporary event for event and volunteer checks
NEW_EVENT = {
    "title": "CodeSprint",
    "description": "Short coding contest for students",
    "venue": "Room 105",
    "date": "25-12-2026",
    "members": ["aarav mehta"],
    "guests": ["Prof. Demo"],
    "participants": ["Meera Nair"],
    "volunteers": [],
    "need_volunteers": True
}


# 1. GET /club
check("1. GET /club - returns 5 starter clubs",
      requests.get(BASE + "/club"),
      200,
      lambda d: len(d) == 5 and d[0]["club"] == "zense")
check("2. GET /club - club not found",
      requests.get(BASE + "/club", params={"club_name": "ghostclub"}),
      404)

# 2. GET /events
check("3. GET /events - returns 10 starter events sorted by date",
      requests.get(BASE + "/events"),
      200,
      lambda d: len(d) == 10 and d[0]["title"] == "Tech Triad" and d[9]["title"] == "Design Thinking Challenge")
check("4. GET /events - invalid date_after format",
      requests.get(BASE + "/events", params={"date_after": "2026-11-01"}),
      400)

# 3. GET /analytics/core
check("5. GET /analytics/core - zense core counts from starter data",
      requests.get(BASE + "/analytics/core", params={"club_name": CLUB}),
      200,
      lambda d: d == {"aarav mehta": 1, "isha kulkarni": 2, "rohan desai": 1})
check("6. GET /analytics/core - unknown core member returns empty",
      requests.get(BASE + "/analytics/core", params={"core_name": "nobody"}),
      200,
      lambda d: d == {})

# 4. GET /analytics/member
check("7. GET /analytics/member - zense member counts from starter data",
      requests.get(BASE + "/analytics/member", params={"club_name": CLUB}),
      200,
      lambda d: d == {"Ananya Rao": 1, "Kabir Shah": 2, "Dev Patel": 2, "Meera Nair": 1})
check("8. GET /analytics/member - unknown member returns empty",
      requests.get(BASE + "/analytics/member", params={"member": "nobody"}),
      200,
      lambda d: d == {})

# 5. GET /analytics/students
check("9. GET /analytics/students - Aarav Mehta participated in 3 events",
      requests.get(BASE + "/analytics/students", params={"student": "Aarav Mehta"}),
      200,
      lambda d: d == {"Aarav Mehta": 3})
check("10. GET /analytics/students - unknown student returns empty",
      requests.get(BASE + "/analytics/students", params={"student": "nobody"}),
      200,
      lambda d: d == {})

# 6. POST /club
check("11. POST /club - create new club",
      requests.post(BASE + "/club", params={"club_name": TEMP_CLUB, "password": TEMP_PASS}),
      201)
check("12. POST /club - duplicate starter club rejected",
      requests.post(BASE + "/club", params={"club_name": CLUB, "password": TEMP_PASS}),
      409)

# 7. PATCH /club
check("13. PATCH /club - rename club and change password",
      requests.patch(BASE + "/club", params={
          "initial_club_name": TEMP_CLUB,
          "new_club_name": RENAMED_CLUB,
          "new_password": RENAMED_PASS,
          "initial_password": TEMP_PASS
      }),
      200)
check("14. PATCH /club - wrong initial password",
      requests.patch(BASE + "/club", params={
          "initial_club_name": RENAMED_CLUB,
          "new_club_name": "otherclub",
          "new_password": "OtherClub@123",
          "initial_password": WRONG_PASS
      }),
      403)

# 8. DELETE /club
check("15. DELETE /club - delete renamed test club",
      requests.delete(BASE + "/club", params={"club_name": RENAMED_CLUB, "password": RENAMED_PASS}),
      204)
check("16. DELETE /club - missing password param",
      requests.delete(BASE + "/club", params={"club_name": CLUB}),
      422)

# 9. POST /events
check("17. POST /events - add event as club core",
      requests.post(BASE + "/events",
                    params={"role": "club core", "club": CLUB, "password": PASS},
                    json=NEW_EVENT),
      201)
check("18. POST /events - duplicate starter event rejected",
      requests.post(BASE + "/events",
                    params={"role": "club core", "club": CLUB, "password": PASS},
                    json={"title": "Tech Triad", "date": "05-11-2026"}),
      409)

# 10. PATCH /events
check("19. PATCH /events - update venue as club member",
      requests.patch(BASE + "/events",
                     params={"event": "CodeSprint", "club": CLUB, "role": "club member", "password": PASS},
                     json={"venue": "Seminar Hall A"}),
      200)
check("20. PATCH /events - student role denied",
      requests.patch(BASE + "/events",
                     params={"event": "CodeSprint", "club": CLUB, "role": "student", "password": PASS},
                     json={"venue": "Room 999"}),
      403)

# 11. POST /{club_name}/{event_name}/volunteer
check("21. POST /{club_name}/{event_name}/volunteer - add volunteer",
      requests.post(BASE + "/" + CLUB + "/CodeSprint/volunteer",
                    params={"volunteer": "kiran", "event": "CodeSprint", "password": PASS}),
      201)
check("22. POST /{club_name}/{event_name}/volunteer - duplicate volunteer rejected",
      requests.post(BASE + "/" + CLUB + "/CodeSprint/volunteer",
                    params={"volunteer": "kiran", "event": "CodeSprint", "password": PASS}),
      409)

# 12. GET /{club_name}/{event_name}/volunteers
check("23. GET /{club_name}/{event_name}/volunteers - confirms volunteer was added",
      requests.get(BASE + "/" + CLUB + "/CodeSprint/volunteers"),
      200,
      lambda d: d == ["kiran"])
check("24. GET /{club_name}/{event_name}/volunteers - event not found",
      requests.get(BASE + "/" + CLUB + "/NoSuchEvent/volunteers"),
      404)

# 13. DELETE /events
check("25. DELETE /events - delete test event as club core",
      requests.delete(BASE + "/events",
                      params={"club": CLUB, "role": "club core", "title": "CodeSprint", "password": PASS}),
      204)
check("26. DELETE /events - missing role param",
      requests.delete(BASE + "/events",
                      params={"club": CLUB, "title": "Tech Triad", "password": PASS}),
      422)

# 14. POST /{club_name}/club_member
check("27. POST /{club_name}/club_member - add member",
      requests.post(BASE + "/" + CLUB + "/club_member",
                    params={"password": PASS},
                    json={"name": "test member", "isCore": False}),
      201)
check("28. POST /{club_name}/club_member - wrong password",
      requests.post(BASE + "/" + CLUB + "/club_member",
                    params={"password": WRONG_PASS},
                    json={"name": "someone else", "isCore": False}),
      403)

# 15. PATCH /{club_name}/club_member
check("29. PATCH /{club_name}/club_member - update member to core",
      requests.patch(BASE + "/" + CLUB + "/club_member",
                     params={"password": PASS},
                     json=[{"name": "test member", "isCore": True}]),
      200)
check("30. PATCH /{club_name}/club_member - member not found",
      requests.patch(BASE + "/" + CLUB + "/club_member",
                     params={"password": PASS},
                     json=[{"name": "ghost member", "isCore": True}]),
      404)

# 16. DELETE /{club_name}/club_member
check("31. DELETE /{club_name}/club_member - delete test member",
      requests.delete(BASE + "/" + CLUB + "/club_member",
                      params={"club_member": "test member", "password": PASS}),
      204)
check("32. DELETE /{club_name}/club_member - deleting same member again fails",
      requests.delete(BASE + "/" + CLUB + "/club_member",
                      params={"club_member": "test member", "password": PASS}),
      404)

print("\nPassed: " + str(passed) + "   Failed: " + str(failed))
sys.exit(1 if failed > 0 else 0)
