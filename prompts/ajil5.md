# Ажил 5б — AI-аар өгөгдлийн чанарын дүрэм гаргуулах

- **AI:** Claude (Anthropic), загвар: Claude Opus 5.5 (Claude Code CLI) — шинэ яриа, өмнөх контекстгүй
- **Огноо:** 2026-12-17
- Өгөгдөл бүхэлдээ ЗОХИОМОЛ тул AI-д өгөхөд зөвшөөрөгдсөн (лабын заавар).

## Prompt

```text
Доорх өгөгдлийн толь (спецификаци) болон staff.csv-ийн эхний 10 мөрийг хар.
Өгөгдлийн чанарын шалгах дүрмүүдийн жагсаалт гарга. Дүрэм бүрт: код, дүрэм,
ISO/IEC 25012-ийн хэмжүүр (Uniqueness, Completeness, Validity, Consistency,
Accuracy, Timeliness).

<DATA_DICTIONARY.md-ийн бүтэн агуулга>
<staff.csv: толгой мөр + эхний 10 өгөгдлийн мөр (S10001–S10010)>
```

## AI-ийн хариулт (гол хэсэг, засваргүй)

| # | Дүрэм | Хэмжүүр |
|---|---|---|
| R1 | `staff_id` давтагдашгүй, `S\d{5}` хэлбэр | Uniqueness / Validity |
| R2 | Бүх талбараараа давхардсан мөр | Uniqueness |
| R3 | Заавал талбарууд хоосон биш; `-`, `0`, `мэдээлэл байхгүй` нь хоосонд тооцно | Completeness |
| R4 | `lastname`, `firstname` зөвхөн кирилл үсэг, `-`; эхэнд/төгсгөлд зай байхгүй | Validity |
| R5 | `unit_id` `units.csv`-д байх; `unit_name` нь `unit_id`-тэй таарах | Accuracy |
| R6 | `job_title` 11 утгын жагсаалтад | Validity |
| R7 | `education` ∈ {Бакалавр, Магистр, Доктор} | Validity |
| R8 | `email` нэг хаяг, `local@domain.tld`; **домэйн нь `example.edu` байх** | Validity |
| R9 | **`email`-ийн локал хэсэг нь нэрний латин галиг + овгийн эхний үсэг (`oyuunchimeg.m`) байх** | Consistency |
| R10 | `ext_phone` 4 орон, **давтагдашгүй** | Validity / Uniqueness |
| R11 | `room` 3 орон + сонголтоор үсэг | Validity |
| R12 | `hire_date` `YYYY-MM-DD`, as-of-оос хойш биш, **1990 оноос хойш** | Validity |
| R13 | **`updated_at` ≥ `hire_date`** | Consistency |
| R14 | `updated_at` 2 жилээс хуучин бол хуучирсан | Timeliness |
| R15 | **`job_title` = Профессор/Дэд профессор бол `education` = Доктор** | Consistency |

> Тэмдэглэл (AI): эхний 10 мөрөнд зөрчил харагдахгүй байна; S10004-ийн hire_date
> (2026-04-02) as-of-оос өмнө тул хүчинтэй.
