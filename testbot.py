import unittest
from unittest.mock import patch
from datetime import date, timedelta, datetime

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from hw import (
    AddressBook, Record, Phone, Name, Birthday,
    PhoneFormatInvalid, Field
)
from main import (
    parse_input, add_contact, change_contact,
    show_phone, show_all, add_birthday, show_birthday, birthdays
)


# ---------------------------------------------------------------------------
# Field / Name / Phone / Birthday
# ---------------------------------------------------------------------------

class TestField(unittest.TestCase):
    def test_field_stores_value(self):
        f = Field("hello")
        self.assertEqual(f.value, "hello")

    def test_field_str(self):
        self.assertEqual(str(Field(42)), "42")


class TestName(unittest.TestCase):
    def test_valid_name(self):
        n = Name("Alice")
        self.assertEqual(n.value, "Alice")

    def test_empty_name_raises(self):
        with self.assertRaises(ValueError):
            Name("")

    def test_whitespace_name_raises(self):
        with self.assertRaises(ValueError):
            Name("   ")


class TestPhone(unittest.TestCase):
    def test_valid_phone(self):
        p = Phone("0991234567")
        self.assertEqual(p.value, "0991234567")

    def test_too_short_raises(self):
        with self.assertRaises(PhoneFormatInvalid):
            Phone("12345")

    def test_too_long_raises(self):
        with self.assertRaises(PhoneFormatInvalid):
            Phone("12345678901")

    def test_letters_raise(self):
        with self.assertRaises(PhoneFormatInvalid):
            Phone("abcdefghij")

    def test_mixed_raises(self):
        with self.assertRaises(PhoneFormatInvalid):
            Phone("0991234abc")


class TestBirthday(unittest.TestCase):
    def test_valid_birthday(self):
        b = Birthday("25.12.1990")
        self.assertEqual(str(b), "25.12.1990")

    def test_stores_date_object(self):
        b = Birthday("01.01.2000")
        self.assertEqual(b.value, date(2000, 1, 1))

    def test_wrong_format_raises(self):
        with self.assertRaises(ValueError):
            Birthday("1990-12-25")

    def test_wrong_format_slash_raises(self):
        with self.assertRaises(ValueError):
            Birthday("25/12/1990")

    def test_invalid_date_raises(self):
        with self.assertRaises(ValueError):
            Birthday("31.02.1990")

    def test_str_output_format(self):
        b = Birthday("07.03.1995")
        self.assertEqual(str(b), "07.03.1995")


# ---------------------------------------------------------------------------
# Record
# ---------------------------------------------------------------------------

class TestRecord(unittest.TestCase):
    def setUp(self):
        self.record = Record("John")

    def test_name_set(self):
        self.assertEqual(self.record.name.value, "John")

    def test_add_phone(self):
        self.record.add_phone("0991234567")
        self.assertEqual(len(self.record.phones), 1)
        self.assertEqual(self.record.phones[0].value, "0991234567")

    def test_add_duplicate_phone_ignored(self):
        self.record.add_phone("0991234567")
        self.record.add_phone("0991234567")
        self.assertEqual(len(self.record.phones), 1)

    def test_add_invalid_phone_raises(self):
        with self.assertRaises(PhoneFormatInvalid):
            self.record.add_phone("123")

    def test_remove_phone(self):
        self.record.add_phone("0991234567")
        result = self.record.remove_phone("0991234567")
        self.assertTrue(result)
        self.assertEqual(len(self.record.phones), 0)

    def test_remove_nonexistent_phone_returns_false(self):
        result = self.record.remove_phone("0000000000")
        self.assertFalse(result)

    def test_edit_phone(self):
        self.record.add_phone("0991234567")
        result = self.record.edit_phone("0991234567", "0997654321")
        self.assertTrue(result)
        self.assertEqual(self.record.phones[0].value, "0997654321")

    def test_edit_nonexistent_phone_returns_false(self):
        result = self.record.edit_phone("0000000000", "0991234567")
        self.assertFalse(result)

    def test_edit_to_invalid_phone_raises(self):
        self.record.add_phone("0991234567")
        with self.assertRaises(PhoneFormatInvalid):
            self.record.edit_phone("0991234567", "bad")

    def test_find_phone(self):
        self.record.add_phone("0991234567")
        found = self.record.find_phone("0991234567")
        self.assertIsNotNone(found)
        self.assertEqual(found.value, "0991234567")

    def test_find_phone_not_found(self):
        result = self.record.find_phone("0000000000")
        self.assertIsNone(result)

    def test_add_birthday(self):
        self.record.add_birthday("15.06.1990")
        self.assertEqual(str(self.record.birthday), "15.06.1990")

    def test_add_invalid_birthday_raises(self):
        with self.assertRaises(ValueError):
            self.record.add_birthday("1990-06-15")

    def test_str_with_phones_and_birthday(self):
        self.record.add_phone("0991234567")
        self.record.add_birthday("01.01.1990")
        s = str(self.record)
        self.assertIn("John", s)
        self.assertIn("0991234567", s)
        self.assertIn("01.01.1990", s)

    def test_str_no_phones(self):
        s = str(self.record)
        self.assertIn("no phones", s)


# ---------------------------------------------------------------------------
# AddressBook
# ---------------------------------------------------------------------------

class TestAddressBook(unittest.TestCase):
    def setUp(self):
        self.book = AddressBook()
        self.record = Record("Alice")
        self.record.add_phone("0991234567")
        self.book.add_record(self.record)

    def test_add_and_find_record(self):
        found = self.book.find("Alice")
        self.assertIsNotNone(found)
        self.assertEqual(found.name.value, "Alice")

    def test_find_nonexistent_returns_none(self):
        self.assertIsNone(self.book.find("Nobody"))

    def test_delete_record(self):
        self.book.delete("Alice")
        self.assertIsNone(self.book.find("Alice"))

    def test_delete_nonexistent_returns_none(self):
        result = self.book.delete("Ghost")
        self.assertIsNone(result)

    def test_get_birthdays_empty_when_no_birthdays(self):
        result = self.book.get_birthdays()
        self.assertEqual(result, [])

    def test_get_birthdays_returns_upcoming(self):
        upcoming_date = date.today() + timedelta(days=3)
        self.record.add_birthday(upcoming_date.strftime("%d.%m.%Y"))
        result = self.book.get_birthdays()
        names = [u["name"] for u in result]
        self.assertIn("Alice", names)

    def test_get_birthdays_skips_far_future(self):
        far_date = date.today() + timedelta(days=30)
        self.record.add_birthday(far_date.strftime("%d.%m.%Y"))
        result = self.book.get_birthdays()
        self.assertEqual(result, [])


# ---------------------------------------------------------------------------
# parse_input
# ---------------------------------------------------------------------------

class TestParseInput(unittest.TestCase):
    def test_command_only(self):
        cmd, args = parse_input("hello")
        self.assertEqual(cmd, "hello")
        self.assertEqual(args, [])

    def test_command_with_args(self):
        cmd, args = parse_input("add John 0991234567")
        self.assertEqual(cmd, "add")
        self.assertEqual(args, ["John", "0991234567"])

    def test_command_uppercased_normalized(self):
        cmd, args = parse_input("ADD John 0991234567")
        self.assertEqual(cmd, "add")

    def test_leading_trailing_spaces(self):
        cmd, args = parse_input("  hello  ")
        self.assertEqual(cmd, "hello")


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------

class TestAddContact(unittest.TestCase):
    def setUp(self):
        self.book = AddressBook()

    def test_add_new_contact(self):
        result = add_contact(["John", "0991234567"], self.book)
        self.assertIn("added", result.lower())
        self.assertIsNotNone(self.book.find("John"))

    def test_add_phone_to_existing_contact(self):
        add_contact(["John", "0991234567"], self.book)
        result = add_contact(["John", "0997654321"], self.book)
        self.assertIn("updated", result.lower())
        self.assertEqual(len(self.book.find("John").phones), 2)

    def test_add_contact_invalid_phone(self):
        result = add_contact(["John", "123"], self.book)
        self.assertIn("10 digits", result.lower())

    def test_add_contact_missing_args(self):
        result = add_contact(["John"], self.book)
        self.assertIsInstance(result, str)


class TestChangeContact(unittest.TestCase):
    def setUp(self):
        self.book = AddressBook()
        r = Record("John")
        r.add_phone("0991234567")
        self.book.add_record(r)

    def test_change_phone(self):
        result = change_contact(["John", "0991234567", "0997654321"], self.book)
        self.assertIn("updated", result.lower())
        self.assertEqual(self.book.find("John").phones[0].value, "0997654321")

    def test_change_nonexistent_contact(self):
        result = change_contact(["Nobody", "0991234567", "0997654321"], self.book)
        self.assertIn("not found", result.lower())

    def test_change_nonexistent_old_phone(self):
        result = change_contact(["John", "0000000000", "0997654321"], self.book)
        self.assertIn("not found", result.lower())

    def test_change_to_invalid_phone(self):
        result = change_contact(["John", "0991234567", "bad"], self.book)
        self.assertIn("10 digits", result.lower())

    def test_change_missing_args(self):
        result = change_contact(["John"], self.book)
        self.assertIsInstance(result, str)


class TestShowPhone(unittest.TestCase):
    def setUp(self):
        self.book = AddressBook()
        r = Record("John")
        r.add_phone("0991234567")
        self.book.add_record(r)

    def test_show_existing(self):
        result = show_phone(["John"], self.book)
        self.assertIn("0991234567", result)

    def test_show_nonexistent(self):
        result = show_phone(["Ghost"], self.book)
        self.assertIn("not found", result.lower())

    def test_show_missing_args(self):
        result = show_phone([], self.book)
        self.assertIsInstance(result, str)


class TestShowAll(unittest.TestCase):
    def test_empty_book(self):
        book = AddressBook()
        result = show_all(book)
        self.assertIn("no contacts", result.lower())

    def test_shows_all_contacts(self):
        book = AddressBook()
        r1 = Record("Alice")
        r1.add_phone("0991111111")
        r2 = Record("Bob")
        r2.add_phone("0992222222")
        book.add_record(r1)
        book.add_record(r2)
        result = show_all(book)
        self.assertIn("Alice", result)
        self.assertIn("Bob", result)


class TestAddBirthday(unittest.TestCase):
    def setUp(self):
        self.book = AddressBook()
        self.book.add_record(Record("John"))

    def test_add_valid_birthday(self):
        result = add_birthday(["John", "15.06.1990"], self.book)
        self.assertIn("saved", result.lower())
        self.assertEqual(str(self.book.find("John").birthday), "15.06.1990")

    def test_add_birthday_invalid_format(self):
        result = add_birthday(["John", "1990-06-15"], self.book)
        self.assertIn("dd.mm.yyyy", result.lower())

    def test_add_birthday_invalid_date(self):
        result = add_birthday(["John", "31.02.1990"], self.book)
        self.assertIn("invalid", result.lower())

    def test_add_birthday_nonexistent_contact(self):
        result = add_birthday(["Ghost", "15.06.1990"], self.book)
        self.assertIn("not found", result.lower())

    def test_add_birthday_missing_args(self):
        result = add_birthday(["John"], self.book)
        self.assertIsInstance(result, str)


class TestShowBirthday(unittest.TestCase):
    def setUp(self):
        self.book = AddressBook()
        r = Record("John")
        r.add_birthday("15.06.1990")
        self.book.add_record(r)

    def test_show_birthday(self):
        result = show_birthday(["John"], self.book)
        self.assertIn("15.06.1990", result)

    def test_show_birthday_no_birthday_set(self):
        self.book.add_record(Record("Jane"))
        result = show_birthday(["Jane"], self.book)
        self.assertIn("no birthday", result.lower())

    def test_show_birthday_nonexistent_contact(self):
        result = show_birthday(["Ghost"], self.book)
        self.assertIn("not found", result.lower())

    def test_show_birthday_missing_args(self):
        result = show_birthday([], self.book)
        self.assertIsInstance(result, str)


class TestBirthdaysCommand(unittest.TestCase):
    def test_no_upcoming_birthdays(self):
        book = AddressBook()
        r = Record("John")
        r.add_birthday("15.06.1990")
        book.add_record(r)
        result = birthdays([], book)
        # Either "no upcoming" or a real list — just must not crash
        self.assertIsInstance(result, str)

    def test_upcoming_birthday_included(self):
        book = AddressBook()
        r = Record("Alice")
        upcoming = date.today() + timedelta(days=3)
        r.add_birthday(upcoming.strftime("%d.%m.%Y"))
        book.add_record(r)
        result = birthdays([], book)
        self.assertIn("Alice", result)

    def test_empty_book_returns_message(self):
        book = AddressBook()
        result = birthdays([], book)
        self.assertIn("no upcoming", result.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)


# ---------------------------------------------------------------------------
# Coverage gap tests
# ---------------------------------------------------------------------------

class TestGetHelp(unittest.TestCase):
    def test_get_help_contains_all_commands(self):
        from main import get_help
        h = get_help()
        for cmd in ["add", "change", "phone", "all", "add-birthday", "show-birthday", "birthdays", "hello", "exit"]:
            self.assertIn(cmd, h)


class TestShowAllWithNoBirthday(unittest.TestCase):
    def test_record_str_no_birthday_shown(self):
        r = Record("Eve")
        r.add_phone("0991234567")
        s = str(r)
        self.assertNotIn("birthday", s)

    def test_record_str_birthday_shown(self):
        r = Record("Eve")
        r.add_phone("0991234567")
        r.add_birthday("20.05.1995")
        s = str(r)
        self.assertIn("20.05.1995", s)


class TestWeekendBirthdayShift(unittest.TestCase):
    def _find_next_weekday(self, weekday):
        today = date.today()
        days_ahead = (weekday - today.weekday()) % 7
        if days_ahead == 0:
            days_ahead = 7
        return today + timedelta(days=days_ahead)

    def test_saturday_birthday_shifts_to_monday(self):
        sat = self._find_next_weekday(5)
        if sat > date.today() + timedelta(days=7):
            self.skipTest("Saturday not in next 7 days")
        book = AddressBook()
        r = Record("SatPerson")
        r.add_birthday(sat.strftime("%d.%m.%Y"))
        book.add_record(r)
        result = book.get_birthdays()
        self.assertEqual(len(result), 1)
        cong_date = datetime.strptime(result[0]["congratulation_date"], "%Y.%m.%d").date()
        self.assertEqual(cong_date.weekday(), 0)  # Monday

    def test_sunday_birthday_shifts_to_monday(self):
        sun = self._find_next_weekday(6)
        if sun > date.today() + timedelta(days=7):
            self.skipTest("Sunday not in next 7 days")
        book = AddressBook()
        r = Record("SunPerson")
        r.add_birthday(sun.strftime("%d.%m.%Y"))
        book.add_record(r)
        result = book.get_birthdays()
        self.assertEqual(len(result), 1)
        cong_date = datetime.strptime(result[0]["congratulation_date"], "%Y.%m.%d").date()
        self.assertEqual(cong_date.weekday(), 0)  # Monday

    def test_weekday_birthday_not_shifted(self):
        # Find a weekday in next 7 days (Mon–Fri)
        today = date.today()
        target = None
        for i in range(1, 8):
            d = today + timedelta(days=i)
            if d.weekday() < 5:
                target = d
                break
        book = AddressBook()
        r = Record("WeekdayPerson")
        r.add_birthday(target.strftime("%d.%m.%Y"))
        book.add_record(r)
        result = book.get_birthdays()
        self.assertEqual(len(result), 1)
        cong_date = datetime.strptime(result[0]["congratulation_date"], "%Y.%m.%d").date()
        self.assertEqual(cong_date, target)  # unchanged


class TestInputErrorDecorator(unittest.TestCase):
    def test_value_error_caught(self):
        result = add_birthday(["John", "not-a-date"], AddressBook())
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

    def test_phone_format_invalid_caught(self):
        book = AddressBook()
        result = add_contact(["John", "bad"], book)
        self.assertIn("10 digits", result.lower())

    def test_key_error_caught(self):
        result = show_phone(["NonExistent"], AddressBook())
        self.assertIn("not found", result.lower())

    def test_index_error_caught(self):
        result = show_phone([], AddressBook())
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)


class TestMultiplePhonesPerContact(unittest.TestCase):
    def test_add_multiple_phones(self):
        book = AddressBook()
        add_contact(["John", "0991111111"], book)
        add_contact(["John", "0992222222"], book)
        add_contact(["John", "0993333333"], book)
        record = book.find("John")
        self.assertEqual(len(record.phones), 3)

    def test_show_phone_multiple(self):
        book = AddressBook()
        add_contact(["John", "0991111111"], book)
        add_contact(["John", "0992222222"], book)
        result = show_phone(["John"], book)
        self.assertIn("0991111111", result)
        self.assertIn("0992222222", result)


class TestBirthdayEdgeCases(unittest.TestCase):
    def test_birthday_today_included(self):
        book = AddressBook()
        r = Record("TodayPerson")
        today = date.today()
        # Only add if today is a weekday
        if today.weekday() < 5:
            r.add_birthday(today.strftime("%d.%m.%Y"))
            book.add_record(r)
            result = book.get_birthdays()
            names = [u["name"] for u in result]
            self.assertIn("TodayPerson", names)

    def test_birthday_8_days_away_not_included(self):
        book = AddressBook()
        r = Record("FarPerson")
        far = date.today() + timedelta(days=8)
        r.add_birthday(far.strftime("%d.%m.%Y"))
        book.add_record(r)
        result = book.get_birthdays()
        names = [u["name"] for u in result]
        self.assertNotIn("FarPerson", names)

    def test_overwrite_birthday(self):
        r = Record("John")
        r.add_birthday("01.01.1990")
        r.add_birthday("15.06.1995")
        self.assertEqual(str(r.birthday), "15.06.1995")


class TestPhoneBoundary(unittest.TestCase):
    def test_exactly_10_digits_valid(self):
        p = Phone("1234567890")
        self.assertEqual(p.value, "1234567890")

    def test_9_digits_invalid(self):
        with self.assertRaises(PhoneFormatInvalid):
            Phone("123456789")

    def test_11_digits_invalid(self):
        with self.assertRaises(PhoneFormatInvalid):
            Phone("12345678901")

    def test_phone_with_spaces_invalid(self):
        with self.assertRaises(PhoneFormatInvalid):
            Phone("0991 23456")

    def test_phone_with_dashes_invalid(self):
        with self.assertRaises(PhoneFormatInvalid):
            Phone("099-123-456")