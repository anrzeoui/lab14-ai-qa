#!/usr/bin/env python3
"""
Лаб 14, Ажил 4: synthetic хэрэглэгчийн өгөгдлийн чанарын шалгалт.

Ажиллуулах:  python3 check_data.py users.csv
Шалгах зүйлс: мөрийн тоо, хоосон талбар, и-мэйлийн формат, и-мэйлийн давхардал,
насны муж (0 < age < 120). Мөрийн дугаар: толгой = 1, эхний өгөгдлийн мөр = 2.
Асуудал олдвол exit code 1, цэвэр бол 0.
"""
import csv
import re
import sys
from collections import defaultdict

FIELDS = ["name", "email", "age", "country", "role"]
EXPECTED_ROWS = 20
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def check(path):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            problems.append(f"Толгой мөр: {reader.fieldnames} — хүлээгдэж буй {FIELDS}")
        rows = list(enumerate(reader, start=2))

    if len(rows) != EXPECTED_ROWS:
        problems.append(f"Мөрийн тоо: {len(rows)} — хүлээгдэж буй {EXPECTED_ROWS}")

    emails = defaultdict(list)
    for n, r in rows:
        for field in FIELDS:
            value = r.get(field)
            if value is None or value.strip() == "":
                problems.append(f"Мөр {n}: {field} хоосон")

        email = (r.get("email") or "").strip()
        if email:
            if not EMAIL_RE.match(email):
                problems.append(f"Мөр {n}: email={email!r} — формат буруу")
            emails[email.lower()].append(n)

        age = (r.get("age") or "").strip()
        if age:
            try:
                a = int(age)
            except ValueError:
                problems.append(f"Мөр {n}: age={age!r} — бүхэл тоо биш")
            else:
                if not 0 < a < 120:
                    problems.append(f"Мөр {n}: age={a} — мужаас гадуур")

    for email, lines in emails.items():
        if len(lines) > 1:
            problems.append(f"Мөр {', '.join(map(str, lines))}: {email} давхардсан")

    return len(rows), problems


def main():
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py users.csv")
    count, problems = check(sys.argv[1])
    print(f"Файл: {sys.argv[1]} — {count} мөр")
    for p in problems:
        print(p)
    print(f"Нийт асуудал: {len(problems)}" if problems else "Асуудал олдсонгүй — цэвэр.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
