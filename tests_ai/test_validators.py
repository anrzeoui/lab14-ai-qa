"""
AI (Claude Opus 5.5)-ийн бичсэн тестүүд — validators.py-г БҮТНЭЭР нь (docstring
спецификаци + код) өгч "код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич"
гэсэн prompt-оор үүсгэв (prompts/ajil2.md). Засахаас ӨМНӨХ түүхий хувилбар.
"""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------- is_valid_email
# Дүрэм 1: '@' яг НЭГ
def test_email_simple_valid():
    assert is_valid_email("user@example.com") is True


def test_email_without_at_is_invalid():
    assert is_valid_email("user.example.com") is False


def test_email_with_two_at_signs_is_invalid():
    assert is_valid_email("user@@example.com") is False


def test_email_with_at_in_local_and_domain_is_invalid():
    assert is_valid_email("a@b@example.com") is False


# Дүрэм 2: '@'-ийн дараах хэсэгт дор хаяж нэг '.'
def test_email_domain_without_dot_is_invalid():
    assert is_valid_email("user@localhost") is False


def test_email_domain_with_short_tld_is_valid():
    assert is_valid_email("a@b.co") is True


def test_email_dot_only_in_local_part_is_invalid():
    assert is_valid_email("first.last@examplecom") is False


def test_email_domain_starting_with_dot_follows_spec_literally():
    # ӨӨРӨӨ ЗАСАВ: AI "a@.com"-ийг хүчингүй гэж таамагласан. Спецификацийн 2-р дүрэм
    # зөвхөн "'@'-ийн дараа дор хаяж нэг '.'" гэдэг — домэйн нэр хоосон байж болохгүй
    # гэсэн дүрэм алга. Спецификаци тодорхойгүй тул үгчилсэн тайлбарыг сонгож,
    # README-ийн "Тодруулах асуулт"-д бүртгэв.
    assert is_valid_email("a@.com") is True


# Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш
def test_email_empty_local_part_is_invalid():
    assert is_valid_email("@example.com") is False


# Дүрэм 4: test.com домэйныг хүлээж авахгүй
def test_email_test_com_domain_is_rejected():
    assert is_valid_email("user@test.com") is False


def test_email_test_com_uppercase_is_rejected():
    # Домэйн нэр том/жижиг үсэг ялгадаггүй
    assert is_valid_email("A@TEST.COM") is False


def test_email_similar_domain_is_not_rejected():
    assert is_valid_email("user@mytest.com") is True


def test_email_empty_string_is_invalid():
    assert is_valid_email("") is False


# ------------------------------------------------------------- password_strength
@pytest.mark.parametrize("pw", ["", "a", "abc123", "abcd123"])
def test_password_shorter_than_8_is_weak(pw):
    assert password_strength(pw) == "weak"


def test_password_7_chars_with_letters_and_digits_is_weak():
    assert password_strength("abc1234") == "weak"


def test_password_8_letters_only_is_medium():
    assert password_strength("abcdefgh") == "medium"


def test_password_8_digits_only_is_medium():
    assert password_strength("12345678") == "medium"


def test_password_8_symbols_only_is_medium():
    assert password_strength("!@#$%^&*") == "medium"


def test_password_exactly_8_letters_and_digits_is_strong():
    assert password_strength("abcd1234") == "strong"


def test_password_long_mixed_is_strong():
    assert password_strength("CorrectHorse42Battery") == "strong"
