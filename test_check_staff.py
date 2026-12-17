"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (check_accuracy, check_completeness, check_consistency,
                         check_timeliness, check_uniqueness, check_validity,
                         k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []



def codes(found):
    """[(мөр, шалтгаан), ...] -> [(мөр, дүрмийн_код), ...]"""
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------------ Uniqueness
def test_u2_same_id_different_person_lower_row_is_found():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_person_with_extra_space_is_not_another_person():
    # Нэрний илүү зай нь K2 (Consistency) — U2 гэж давхар тоолохгүй
    rows = rows_of(row(), row(firstname="Болд ", room="305"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
@pytest.mark.parametrize("value", ["", "   ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_c1_required_field_placeholder_is_found(value):
    assert codes(check_completeness(rows_of(row(email=value)))) == [(2, "C1")]


def test_c2_optional_field_placeholder_is_found():
    assert codes(check_completeness(rows_of(row(room="-"), row(ext_phone="0")))) == [(2, "C2"), (3, "C2")]


def test_completeness_optional_truly_empty_and_clean_row_are_not_violations():
    assert check_completeness(rows_of(row(), row(ext_phone="", room=""))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("email, code", [
    ("a.b@example.edu; info@example.edu", "V2"),
    ("a.b@example.edu, info@example.edu", "V2"),
    ("a.b@example.edu info@example.edu", "V2"),
    ("a.b@@example.edu", "V3"),
    ("a.bexample.edu", "V3"),
    ("a.b@example", "V3"),
    ("a.b@example.edu.", "V3"),
])
def test_validity_bad_email_is_found(email, code):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, code)]


@pytest.mark.parametrize("field, value, code", [
    ("staff_id", "S1001", "V1"),
    ("ext_phone", "12345", "V4"),
    ("room", "304a", "V5"),          # латин 'a' — кирилл жижиг үсэг биш
    ("hire_date", "2019/03/15", "V6"),
    ("hire_date", "2026-13-01", "V6"),
    ("hire_date", "2026-09-02", "V7"),  # as-of-оос 1 өдрийн дараа
    ("updated_at", "01.03.2026", "V8"),
])
def test_validity_bad_format_is_found(field, value, code):
    assert codes(check_validity(rows_of(row(**{field: value})))) == [(2, code)]


def test_validity_clean_rows_and_boundaries_are_not_violations():
    rows = rows_of(row(), row(room="321а", hire_date="2026-09-01"),  # кирилл 'а', as-of өдөр
                   row(room="мэдээлэл байхгүй", ext_phone="0", email=""))  # орлуулагч = C, V биш
    assert check_validity(rows) == []


# ------------------------------------------------------------------ Consistency
def test_k1_latin_lookalike_letter_in_name_is_found():
    rows = rows_of(row(firstname="Жaргал"), row(lastname="Эpдэнэ"))  # латин a, p
    assert codes(check_consistency(rows)) == [(2, "K1"), (3, "K1")]


def test_k2_extra_spaces_in_name_are_found():
    rows = rows_of(row(firstname=" Чинбат"), row(lastname="Номин  "), row(firstname="Бат  Болд"))
    assert codes(check_consistency(rows)) == [(2, "K2"), (3, "K2"), (4, "K2")]


@pytest.mark.parametrize("value", ["MSc", "Master", "магистр", "Магистр ", "Бакалавр.", "Доктор (Ph.D)"])
def test_k4_education_variant_is_found(value):
    assert codes(check_consistency(rows_of(row(education=value)))) == [(2, "K4")]


def test_k3_job_title_outside_list_is_found():
    assert codes(check_consistency(rows_of(row(job_title="Лаборант")))) == [(2, "K3")]


def test_consistency_clean_rows_are_not_violations():
    rows = rows_of(row(), row(lastname="Бат-Эрдэнэ", firstname="Өнөр", education="Доктор",
                              job_title="Дэд профессор"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_a2_unit_name_mismatch_is_found():
    rows = rows_of(row(unit_id="U02"))  # U02-ын нэр "Программ хангамжийн тэнхим"
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A2")]


def test_a1_unknown_unit_id_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_accuracy_matching_unit_is_not_violation():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_updated_before_2024_09_01_is_stale():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_t1_boundary_2024_09_01_is_not_stale():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"), row())) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combination_is_k1():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", job_title="Профессор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_shared_combination_is_not_k1():
    assert k_anonymity(rows_of(row(), row(staff_id="S10002"))) == []
