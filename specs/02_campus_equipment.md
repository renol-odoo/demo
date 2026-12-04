# Campus Lab Equipment: Functional Specification

**Module**: `campus_equipment`
**Product Owner**: Campus IT, Product team
**Topic**: Security, user groups, access rights

## 1. Context

The IT lab owns equipment (laptops, cameras, Raspberry Pi and Arduino kits,
VR headsets...). Students regularly need it for their projects. Today, requests
arrive by email and are tracked in a spreadsheet, which leads to lost requests
and double bookings.

The goal of the **Lab Equipment** app is to let students request equipment
themselves, and let the lab team review those requests in one place.

## 2. Roles

The app defines two roles, configured on the user form (*Settings → Users*,
section *Lab Equipment*):

| Role | Who | Description |
|------|-----|-------------|
| **Lab User** | Students | Can borrow equipment |
| **Lab Manager** | Lab team | Manages the equipment and reviews all the requests. A Lab Manager is also a Lab User. |

## 3. User stories

* **US1:** As a *Lab User*, I want to see the list of lab equipment, so that I
  know what I can borrow.
* **US2:** As a *Lab User*, I want to create a loan request (equipment, dates,
  reason), so that I can get the equipment I need for my project.
* **US3:** As a *Lab User*, I want to see **my** requests and their status, so
  that I know whether I can pick up the equipment.
* **US4:** As a *Lab Manager*, I want to see **all** the requests of all
  students, so that I can review them.
* **US5:** As a *Lab Manager*, I want to approve or refuse a request, and mark
  approved equipment as returned.
* **US6:** As a *Lab Manager*, I want to manage the equipment catalog (create,
  edit, archive).

## 4. Functional rules

### 4.1 Access matrix

| | Lab User | Lab Manager |
|---|---|---|
| See equipment | ✅ | ✅ |
| Create / edit / delete equipment | ❌ | ✅ |
| See loan requests | **Only their own** | **All** |
| Create a loan request | ✅ (for themselves) | ✅ |
| Edit a loan request | Only their own | All |
| Delete a loan request | ❌ | ✅ |
| Approve / refuse / mark as returned | ❌ | ✅ |

### 4.2 Privacy

A student must **never** see the requests of other students (their reason may
contain personal information).

### 4.3 Request lifecycle

`Requested → Approved → Returned`, or `Requested → Refused`.
A piece of equipment cannot be approved for two loans at the same time.

---

# 🎫 Ticket #W-102: "Nobody can work with the Lab Equipment app"

| | |
|---|---|
| **Reported by** | Bob, Lab Manager |
| **Priority** | 🔴 High (the app is unusable) |
| **Version** | 20.0 |

> Hello,
>
> We deployed the new Lab Equipment app this morning, and it does not work at all:
>
> * When I log in and go to **Lab Equipment → Loan Requests**, the list is
>   **empty**. Yet I know Alice and Charlie made requests (they told me), so I
>   can't approve anything. Same thing with the `admin` account.
> * Alice told me that when **she** opens a piece of equipment and clicks
>   **Request a Loan**, she gets an **"Access Error"** message, so she can't
>   request anything. She also says there is no *Loan Requests* menu for her.
>
> Can you have a look ASAP? Students need their equipment for their projects
> this week.
>
> Thanks,
> Bob

**Steps to reproduce**
1. Log in as `bob` / `bob`.
2. Go to *Lab Equipment → Loan Requests*. The list is empty.
3. Log out, log in as `alice` / `alice`.
4. Go to *Lab Equipment → Equipment*, open *Raspberry Pi 5 kit* (or any
   available equipment) and click **Request a Loan**. An access error is
   displayed.
