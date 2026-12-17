# Ажил 2 — Код → нэгжийн тест (prompt ба AI-ийн хариултын гол хэсэг)

- **AI:** Claude (Anthropic), загвар: Claude Opus 5.5 (Claude Code CLI)
- **Огноо:** 2026-12-17

## Prompt 1 — спецификаци + код (БҮТЭН файл)

```text
Чи QA инженер. Доорх Python модулийн docstring нь СПЕЦИФИКАЦИ, функцууд нь
хэрэгжүүлэлт. is_valid_email ба password_strength-д pytest тестүүд бич.

Дүрэм:
- Тестийг СПЕЦИФИКАЦИЙН дагуу бич. Код спецификациас зөрвөл тестийг кодын
  одоогийн үр дүнд бүү тааруул — спецификацийн хүлээлтийг бич.
- Спецификацийн дүрэм бүрд дор хаяж нэг эерэг, нэг сөрөг тест.
- Зааг утгууд (урт 7/8, '@' 0/1/2 ширхэг) заавал.
- `from validators import ...` гэж импортло.

<validators.py-ийн бүтэн агуулга энд буулгав>
```

### AI-ийн хариултын гол хэсэг

> Спецификацийн 4 дүрэм ба нууц үгийн 3 ангиллыг тус тусад нь тестлэв. Анхааруулга:
> одоогийн код зөвхөн `'@' in email` ба `endswith("@test.com")`-ийг шалгадаг тул
> 1-р (яг нэг '@'), 2-р ('@'-ийн дараа '.'), 3-р (локал хэсэг хоосон биш) дүрмийг
> шалгадаггүй — эдгээр тест УНАХ ёстой. `A@TEST.COM`-ийг домэйн том/жижиг үсэг
> ялгадаггүй гэж үзэж татгалзах ёстой гэж бичлээ. `a@.com`-ийн домэйн хоосон тул
> хүчингүй гэж үзлээ.

Үр дүн: `tests_ai/test_validators.py` (20 тест функц, parametrize-тай нийт 23 тест).
`pytest tests_ai/ -v` → **7 failed, 16 passed** (`results/pytest-ai-before.txt`).

## Prompt 2 — ЗӨВХӨН код (docstring-гүй), туршилт

```text
Доорх Python функцуудэд pytest тест бич. `from validators import ...`.

def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True

def password_strength(pw):
    ... (docstring-гүй код)
```

### AI-ийн хариултын гол хэсэг

> Кодын логикийг баримтжуулах тестүүд бичлээ: '@' байхгүй бол False, `@test.com`-оор
> төгссөн бол False, бусад бүх тохиолдолд True. `endswith` нь том/жижиг үсэг ялгадаг
> тул `someone@TEST.COM` → True, `"@"` → True.

Үр дүн: `tests_ai_code_only/test_validators_code_only.py` → **15 passed**
(`results/pytest-ai-code-only.txt`). Спецификаци өгөөгүй тул AI кодын одоогийн
зан төлөвийг "зөв" гэж үзэж, `"@"` → True гэх мэт алдааг тестээр "баталгаажуулсан".
