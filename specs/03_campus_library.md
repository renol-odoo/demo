# Campus Library: Functional Specification

**Module**: `campus_library`
**Product Owner**: Library, Product team
**Version**: 1.0
**Topic**: Backend, fields, business logic

## 1. Context

The campus library lends books to two kinds of members: **students** and
**staff** (teachers, assistants, researchers). Librarians register each loan in
Odoo. They rely on the **due date** to send reminders and to find late loans.

## 2. User stories

* **US1:** As a librarian, I want to register members with their type (Student
  or Staff).
* **US2:** As a librarian, I want to register a loan (book, member, loan date),
  and have its **due date computed automatically**, so that I don't have to
  compute it by hand.
* **US3:** As a librarian, I want to filter the **late** loans, so that I can
  send reminders.
* **US4:** As a librarian, I want to mark a loan as returned.

## 3. Functional rules

### 3.1 Loan duration

| Member type | Loan duration |
|---|---|
| Student | 14 days |
| Staff | 30 days |

**Due date = loan date + loan duration of the member.**

The due date is **always** consistent with the current data:
* if the loan date changes, the due date is updated;
* if the **member** of a loan is changed (e.g. the librarian selected the wrong
  person), the due date is updated;
* if the **type of a member** changes (e.g. a student is hired as a teaching
  assistant and becomes *Staff*), the due dates of **their loans** are updated.

The due date is computed by the system and cannot be edited manually.

### 3.2 Late loans

A loan is **late** if it has not been returned and its due date is in the past.
Late loans are displayed in red in the list, and can be filtered with the
*Late* filter.

## 4. Acceptance criteria

1. Given Emma is a *Student*, when I create a loan for her on 2 November, the due
   date is 16 November.
2. Given Prof. Martin is *Staff*, when I create a loan for her on 2 November, the
   due date is 2 December.
3. Given I am creating a new loan in the form, when I select the book and then the
   member *Prof. Martin*, the due date displayed is loan date + 30 days, and it
   is still correct after saving.
4. Given a loan for Emma (Student), when I change its member to Prof. Martin
   (Staff), the due date becomes loan date + 30 days.
5. Given Lucas (Student) has an ongoing loan, when I change his type to *Staff*,
   the due date of his loan becomes loan date + 30 days.

## 5. Demo data

| Member | Type | Ongoing loan |
|--------|------|--------------|
| Emma Peeters | Student | *Clean Code*, borrowed 3 days ago |
| Lucas Dubois | Student | *SICP*, borrowed 20 days ago (late!) |
| Prof. Sophie Martin | Staff | *Designing Data-Intensive Applications*, borrowed 20 days ago |

---

# 🎫 Ticket #W-103: "Wrong due dates for staff members"

| | |
|---|---|
| **Reported by** | Marc, Librarian |
| **Priority** | 🟠 Medium (wrong reminders are sent to teachers) |
| **Version** | 20.0 |

> Hello,
>
> Several teachers complained that they received a reminder for a "late" book
> after only two weeks, while they are entitled to 30 days.
>
> I checked: the loans that were imported when we started using the app have the
> correct due date, but **all the loans I create myself for staff members get a
> 14-day due date**, as if they were students.
>
> Also, Lucas just started working as a teaching assistant, so I changed his
> type to *Staff*, but the due date of his current loan didn't change either.
>
> Thanks for your help,
> Marc

**Steps to reproduce**
1. Log in as `admin`, go to *Library → Loans*, click **New**.
2. Select the book *SQL Performance Explained*, then the member *Prof. Sophie
   Martin* (Staff).
3. The due date is *today + 14 days* (expected: *today + 30 days*). Save: the
   due date is still wrong.
4. Go to *Library → Members*, open *Lucas Dubois*, set his type to *Staff* and save.
5. In the *Loans* tab, the due date of *SICP* is unchanged (expected:
   loan date + 30 days).

**Definition of done**
* The acceptance criteria are met.
* An automated test reproduces the problem (it fails before the fix, passes after).
* A Pull Request has been reviewed.
