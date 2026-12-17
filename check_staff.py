#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Туслах
# Толины "Дутуу утгын тухай тохиролцоо": хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй'.
# "байхгүй"-г гарнаас латин v-ээр ("байхгvй") бичсэн тохиолдол байдаг тул латин
# ижил дүрстэй үсгийг кирилл болгож харьцуулна.
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}
LOOKALIKE = str.maketrans({"v": "ү", "y": "у", "a": "а", "e": "е", "o": "о", "p": "р",
                           "c": "с", "x": "х", "k": "к", "m": "м", "t": "т", "h": "н",
                           "b": "в"})
REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
              "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
              "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)   # as-of 2026-09-01-ээс 2 жилийн өмнө

CYR_NAME = re.compile(r"[А-ЯЁӨҮа-яёөү]+(?:-[А-ЯЁӨҮа-яёөү]+)*")
STAFF_ID = re.compile(r"S\d{5}")
EMAIL = re.compile(r"[^@\s,;]+@[^@\s,;]+\.[A-Za-z]{2,}")
MULTI_EMAIL = re.compile(r"[,;\s]")
EXT_PHONE = re.compile(r"\d{4}")
ROOM = re.compile(r"\d{3}[а-яёөү]?")
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def is_missing(value):
    """Утга байхгүй эсвэл орлуулагч утга мөн эсэх (Completeness)."""
    if value is None:
        return True
    return value.strip().lower().translate(LOOKALIKE) in PLACEHOLDERS


def parse_iso(value):
    """'YYYY-MM-DD' хэлбэртэй, бодит огноо бол date, эс бөгөөс None."""
    if not ISO_DATE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1 — бүх талбараараа өмнөх мөртэй ижил (доод мөр нь зөрчил).
    U2 — нэг staff_id өөр овог/нэртэй хүнд олгогдсон (доод мөр нь зөрчил)."""
    found = []
    seen = set()
    owner = {}   # staff_id -> (овог, нэр) анх гарсан мөрөөс
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
        sid = r["staff_id"].strip()
        person = (r["lastname"].strip(), r["firstname"].strip())
        if sid in owner and owner[sid] != person:
            found.append((n, f"U2 {sid} өөр хүнд давхар олгогдсон ({' '.join(owner[sid])} ≠ {' '.join(person)})"))
        owner.setdefault(sid, person)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1 — заавал талбар хоосон/орлуулагч. C2 — заавал биш талбарт орлуулагч утга
    (жинхэнэ хоосон нүд нь заавал биш талбарт зөрчил биш)."""
    found = []
    for n, r in rows:
        for f in REQUIRED:
            if is_missing(r.get(f)):
                found.append((n, f"C1 {f} заавал талбар хоосон/орлуулагч ({r.get(f)!r})"))
        for f in OPTIONAL:
            v = r.get(f) or ""
            if v != "" and is_missing(v):
                found.append((n, f"C2 {f} орлуулагч утга ({v!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат/муж. Утга байгаа (орлуулагч биш) үед л шалгана."""
    found = []
    for n, r in rows:
        v = r["staff_id"]
        if not is_missing(v) and not STAFF_ID.fullmatch(v):
            found.append((n, f"V1 staff_id формат ({v!r})"))
        v = r["email"]
        if not is_missing(v):
            if len([e for e in MULTI_EMAIL.split(v.strip()) if e]) > 1:
                found.append((n, f"V2 нэг нүдэнд олон email ({v!r})"))
            elif not EMAIL.fullmatch(v):
                found.append((n, f"V3 email формат ({v!r})"))
        v = r["ext_phone"]
        if not is_missing(v) and not EXT_PHONE.fullmatch(v):
            found.append((n, f"V4 ext_phone 4 орон биш ({v!r})"))
        v = r["room"]
        if not is_missing(v) and not ROOM.fullmatch(v):
            found.append((n, f"V5 room формат ({v!r})"))
        v = r["hire_date"]
        if not is_missing(v):
            d = parse_iso(v)
            if d is None:
                found.append((n, f"V6 hire_date YYYY-MM-DD биш/бодит огноо биш ({v!r})"))
            elif d > AS_OF:
                found.append((n, f"V7 hire_date as-of ({AS_OF})-оос хойш ({v})"))
        v = r["updated_at"]
        if not is_missing(v) and parse_iso(v) is None:
            found.append((n, f"V8 updated_at YYYY-MM-DD биш ({v!r})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """K1 — овог/нэрэнд кирилл бус үсэг (латин 'a', 'p', 'T' ...).
    K2 — овог/нэрийн эхэнд, төгсгөлд, дотор илүү зай.
    K3 — job_title хяналттай жагсаалтаас гадуур.
    K4 — education яг 'Бакалавр'/'Магистр'/'Доктор' биш."""
    found = []
    for n, r in rows:
        for f in ("lastname", "firstname"):
            v = r[f]
            if is_missing(v):
                continue
            # Зай бүрийг K2 тоолно (толь: "эхэнд, төгсгөлд, дотор нь илүү зай байж болохгүй"),
            # K1 нь зайг хасаад үлдсэн тэмдэгтийг шалгана — нэг зөрчлийг хоёр дүрмээр тоолохгүй.
            if re.search(r"\s", v):
                found.append((n, f"K2 {f} илүү зай ({v!r})"))
            letters = re.sub(r"\s", "", v)
            if not CYR_NAME.fullmatch(letters):
                bad = "".join(sorted({c for c in letters if not re.fullmatch(r"[А-ЯЁӨҮа-яёөү-]", c)}))
                found.append((n, f"K1 {f} кирилл бус тэмдэгт {bad!r} ({v.strip()!r})"))
        v = r["job_title"]
        if not is_missing(v) and v not in JOB_TITLES:
            found.append((n, f"K3 job_title жагсаалтаас гадуур ({v!r})"))
        v = r["education"]
        if not is_missing(v) and v not in EDUCATION:
            found.append((n, f"K4 education бичлэг ({v!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 — unit_id units.csv-д байхгүй. A2 — unit_name нь лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid, name = r["unit_id"], r["unit_name"]
        if is_missing(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад байхгүй ({uid!r})"))
        elif not is_missing(name) and name != units[uid]:
            found.append((n, f"A2 {uid} = {units[uid]!r}, гэтэл unit_name = {name!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 — updated_at < 2024-09-01 (as-of-оос 2 жилээс илүү шинэчлэгдээгүй).
    Формат буруу огноо нь V8-д тоологдоно, энд давхар тоолохгүй."""
    found = []
    for n, r in rows:
        d = parse_iso(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at хуучирсан ({d})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд.
    Утгыг файлд байгаагаар нь (засваргүй) авна — нийтэлсэн файлыг уншигч ч ингэж харна."""
    combos = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[q] for q in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
