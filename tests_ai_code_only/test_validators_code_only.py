"""
Туршилт (Ажил 2): AI (Claude Opus 5.5)-д ЗӨВХӨН кодыг (docstring-гүй) өгч
"энэ функцүүдэд pytest тест бич" гэж бичүүлсэн тестүүд (prompts/ajil2.md).
Засахаас ӨМНӨХ validators.py дээр ажиллуулсан: results/pytest-ai-code-only.txt
"""
import pytest

from validators import is_valid_email, password_strength


def test_valid_email():
    assert is_valid_email("user@example.com") is True


def test_email_without_at_is_invalid():
    assert is_valid_email("userexample.com") is False


def test_test_com_domain_is_rejected():
    assert is_valid_email("someone@test.com") is False


def test_other_domain_ending_in_test_com_is_accepted():
    assert is_valid_email("someone@mytest.com") is True


def test_uppercase_test_com_is_accepted():
    # endswith() нь том/жижиг үсэг ялгадаг
    assert is_valid_email("someone@TEST.COM") is True


def test_email_with_only_at_sign():
    assert is_valid_email("@") is True


def test_empty_email():
    assert is_valid_email("") is False


@pytest.mark.parametrize("pw", ["", "abc", "abc1234"])
def test_short_password_is_weak(pw):
    assert password_strength(pw) == "weak"


@pytest.mark.parametrize("pw", ["abcdefgh", "12345678", "!!!!!!!!"])
def test_password_missing_digit_or_letter_is_medium(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("pw", ["abcd1234", "Passw0rdLong"])
def test_password_with_digit_and_letter_is_strong(pw):
    assert password_strength(pw) == "strong"
