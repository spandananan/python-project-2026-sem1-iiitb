fpass# EMS Server (IIITB Club Event Management)

Made by Team TBD.

## 1. Description

EMS (Event Management System) Server is the backend of an event management system for the clubs of IIIT Bangalore. It is built with **FastAPI** and stores its data in JSON files.


For every club it keeps:

- the **club name**
- its **members** (each member has a name and is marked as a core member or not)
- its **events** (title, description, venue, date, guests, participants, volunteers)

The EMS lets club core members add, edit and delete their club's events, lets students and visitors browse events and clubs, lets a club member manage its members and event volunteers, and gives analytics about how many events core members, members and students took part in.

Data is stored in two files that sit next to `main.py`:

- `data.json` - all clubs with their members and events
- `pass.json` - the password of each club (used to allow changes to that club's data)

---

## 2. Rules

**Permission Rules**

**Data Rules**

Rule 1:
- A club password must have **at least 8 characters, an uppercase letter, a lowercase letter, a digit and a special character**. The same applies to the new password in `PATCH /club`.

Rule 2: 
- Dates must be written as **`DD-MM-YYYY`** and must be a real calendar date (`31-02-2026` is refused). This is checked when adding or editing an event and for `date_after` in `GET /events`.

Rule 3 (Causes Error code 409):
- Two events in the same club cannot have the same title when adding an event (case-insensitive).
- Two clubs cannot have the same name (case-insensitive and whitespaces are ignored). 
- Two volunteers/(club) members/participants cannot have the exact same name (first and last names) for one single event/club. (This is checked in string.strip().lower())

Misc. Rules
- A new event must have a **title** (title can be empty) and a **valid date**.
- Club names are saved in lowercase.
- Names of clubs, events and members are matched case-insensitively and white spaces. Filters in the `GET` endpoints match part of a name, except `event_name` and `member_name` in `GET /club`, which must match the full name.
- `GET /events` returns events sorted by date, earliest first. Events with a missing or invalid date come last.
- Deleting a club also deletes its password, and renaming a club updates its name in both files.

- All `GET` endpoints are open to everyone and need no password.
- Adding and deleting an event, adding, deleting and editing a club or a club member needs the role to be **`club core`** and a **password**, a wrong/missing password returns a error 403 (Access Denied). 
- Editing an event requires the role to be either **`club core`** or **`club member`**. 
- A new club can be created with a password check, and the password it is created with must be strong (Refer to Data Rules).

---
## 3. Roles and permissions

| Role | Meaning in this backend | Permissions implemented |
|---|---|---|
| `Club Core` | A core member / club administrator for the relevant club. | Can create and delete events. Can also update events. |
| `Club Member` | A non-core club member. | Can update events. |
| Participant / Student | A student recorded as attending an event. | default role of client |


### Important permission details

- **Event creation — `POST /events`:** requires a valid club password and `role=Club Core`.
- **Event deletion — `DELETE /events`:** requires a valid club password and `role=Club Core`.
- **Event update — `PATCH /events`:** requires a valid club password and either `role=Club Core` or `role=Club Member`.
- **Club and club-member management:** these endpoints generally require the club password directly; they do not accept a role parameter.
- **Reading data and analytics:** the GET endpoints shown in this file do not require a role or password.

## 4. Pydantic models

Pydantic models validate and describe request data. In this file, all fields in these models are optional because they have defaults of `None`.

### `Event`

Represents an event organised by a club.

| Field | Type | Purpose |
|---|---|---|
| `title` | `str \| None` | Event title. |
| `password` | `str \| None` | Password field accepted by the model; the event-creation handler removes it before saving the event. |
| `description` | `str \| None` | Event description. |
| `venue` | `str \| None` | Event location. |
| `date` | `str \| None` | Event date, expected in `DD-MM-YYYY` format by the date-validation logic. |
| `club` | `str \| None` | Club name associated with the event. |
| `members` | `list[str] \| None` | Names of club members associated with the event. |
| `guests` | `list[str] \| None` | Names of guests. |
| `participants` | `list[str] \| None` | Names of student participants. |
| `volunteers` | `list[str] \| None` | Names of volunteers. |
| `need_volunteers` | `bool \| None` | Whether the event needs volunteers. |

### `Club`

Represents the club-level structure declared in the code.

| Field | Type | Purpose |
|---|---|---|
| `members` | `list[str] \| None` | Club members, according to the model declaration. |
| `events` | `list[Event] \| None` | Events belonging to the club. |

### `Member`

Represents a member of a club.

| Field | Type | Purpose |
|---|---|---|
| `name` | `str \| None` | Member's name. |
| `isCore` | `bool \| None` | `true` for a core member; `false` for a non-core member. |

The club's stored `members` list uses this object shape. The analytics endpoints use `isCore` to distinguish core members from non-core members.

## 5. Stored data structure

A simplified example of the structure in `data.json`:

```json
[
  {
    "club": "zense",
    "members": [
      {
        "name": "aarav mehta",
        "isCore": true
      },
      {
        "name": "ananya rao",
        "isCore": false
      }
    ],
    "events": [
      {
        "title": "Tech Triad",
        "description": "A three-part tech event.",
        "venue": "Extension Campus, Room 101",
        "date": "05-11-2026",
        "members": ["aarav mehta", "ananya rao"],
        "volunteers": ["ananya rao"],
        "guests": ["Dr. Neel Joshi"],
        "participants": ["Meera Nair"],
        "need_volunteers": true
      }
    ]
  }
]
```

`pass.json` stores club credentials separately, in entries shaped like:

```json
[
  {
    "club": "zense",
    "pass": "REPLACE_WITH_A_SECRET_PASSWORD"
  }
]
```
