# Campus Events: Functional Specification

**Module**: `campus_event`
**Product Owner**: Student Life, Product team
**Version**: 1.0
**Topic**: User interface, views, JavaScript

## 1. Context

The Student Life office organizes many events on the campus: hackathons, job
fairs, talks, workshops... Each event has a limited number of seats. The team
needs to see **at a glance** which events are almost full, so they can open
a bigger room or a waiting list, and which are sold out.

## 2. User stories

* **US1:** As an event organizer, I want to create an event with a name, a
  date, a location and a capacity (maximum number of seats).
* **US2:** As an event organizer, I want to update the number of reserved seats
  as registrations come in.
* **US3:** As an event organizer, I want a **colored badge** showing the
  availability of an event, both in the list of events and on the event form,
  so that I immediately see which events need my attention.

## 3. Functional rules

### 3.1 Seats

* *Available seats* = *Capacity* − *Reserved seats*.
* The reserved seats cannot exceed the capacity, and seats cannot be negative.

### 3.2 Availability badge

| Available seats | Badge text | Color |
|---|---|---|
| more than 5 | "**N** seats available" | 🟢 green |
| from 1 to 5 | "Only **N** seats left!" | 🟠 orange |
| 0 | "Sold out" | 🔴 red |

The badge is displayed:
* in the **list** of events (*Campus Events → Events*), one per line;
* on the **event form**, in the *Seats* section.

The badge must **always** reflect the values currently displayed on the screen.
For example, it must update **immediately** when the user changes the capacity
or the reserved seats in the form, without saving or reloading the page.

## 4. Acceptance criteria

1. In the list of events, each event shows a badge with the right text and color
   (see table 3.2).
2. Given I open the form of the event "Odoo Hackathon" (40 seats, 12 reserved),
   the badge shows 🟢 "28 seats available".
3. Given I am on this form, when I set *Reserved Seats* to 37, the badge shows
   🟠 "Only 3 seats left!" immediately. When I set it to 40, it shows
   🔴 "Sold out".
4. Given I am on the form of an event, when I go to the next/previous event with
   the arrows at the top right (pager), the badge shows the availability of the
   event I am now looking at.

## 5. Demo data

| Event | Capacity | Reserved | Expected badge |
|-------|----------|----------|----------------|
| Workshop: Build a web component with OWL | 20 | 17 | 🟠 Only 3 seats left! |
| Odoo Hackathon | 40 | 12 | 🟢 28 seats available |
| IT Job Fair | 200 | 200 | 🔴 Sold out |
| Talk: Web application security 101 | 120 | 35 | 🟢 85 seats available |

---

# 🎫 Ticket #W-102: "The seats badge lies to me"

| | |
|---|---|
| **Reported by** | Nora, Student Life office |
| **Priority** | 🟠 Medium (wrong information displayed, risk of overbooking) |
| **Version** | 20.0 |

> Hi team,
>
> The availability badge is a great idea, but I can't trust it:
>
> * When I open an event and change the number of reserved seats, the badge
>   **doesn't change**. Yesterday I set the Hackathon to 40/40 and the badge
>   still said "28 seats available"! It only seems right after I reload the page (F5).
> * Even worse: when I browse the events with the **arrows** at the top
>   of the form, the badge keeps showing the value of the **first** event I
>   opened. The list view looks fine though.
>
> Could you fix it before the Job Fair registrations open?
>
> Nora

**Steps to reproduce**
1. Log in as `admin`, go to *Campus Events → Events*.
2. Open *Odoo Hackathon*: the badge shows "28 seats available" (OK).
3. Change *Reserved Seats* to `37`. The badge still shows "28 seats available"
   (expected: "Only 3 seats left!").
4. Discard the changes, then click on the **next** arrow (top right) to go to
   *IT Job Fair*. The badge still shows "28 seats available" (expected: "Sold out").

**Definition of done**
* The acceptance criteria are met.
* An automated test reproduces the problem (it fails before the fix, passes after).
* A Pull Request has been reviewed.
