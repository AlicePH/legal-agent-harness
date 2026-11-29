---
name: legal-agent-calibration-harness
description: Калибровка правовых агентов извлечения на экспертно-проверенных кейсах. Использовать при работе с legal-agent-harness: валидации кейсов, прогонах (replay/local-process), отчётах, а также при расширении схемы или адаптеров.
---

# Навык: legal-agent-calibration-harness

## Когда применять

- Нужно проверить/запустить калибровочный набор правового агента.
- Нужно добавить кейсы, адаптер или поле в схему.
- Нужно понять формат событий и требования к экспертному одобрению.
- Нужно извлекать изменения в российские НПА: статью, тип изменения,
  изменяющий акт и даты действия.

## Быстрый старт

```bash
python -m pytest -q tests/test_harness.py
python scripts/run_harness.py validate-cases examples/cases.jsonl
python scripts/run_harness.py replay --cases examples/cases.jsonl \
  --responses examples/responses.jsonl
python scripts/run_harness.py import-calibrations records.jsonl \
  --out examples/calibration_cases.jsonl
python scripts/run_harness.py audit-calibrations records.jsonl \
  --report docs/DATASET-AUDIT.md
python scripts/run_harness.py extract-documents \
  --paths C:\corpus\laws --out out/corpus --cases out/corpus_cases.jsonl
python scripts/run_harness.py report out.json
```

## Рабочий процесс

1. **Прочитать инварианты** в `AGENTS.md` (stdlib-only, без сети, эксперт
   обязателен, точная валидация, редакция секретов, bounded retry).
2. **Кейсы**: JSONL, обязательные поля `source`/`expected` — см.
   `schemas/calibration_case.schema.json`. Валидация — `validate_case`.
3. **Ответы**: JSON-объект с полем `expected`. Replay-адаптер возвращает
   заготовленный ответ без изменений.
4. **Прогон**: `run_case(case, adapter, max_rounds=3)`. События:
   `task → agent_answer → validator_feedback → expert_review → final`.
   `final.needs_expert_approval` всегда `true`.
5. **Адаптеры**: `replay` или `local-process` (локальный процесс, `timeout`
   и `max_output_bytes`). Сеть не использовать.
6. **Проверка**: `python -m pytest -q tests/test_harness.py`.

## Профиль amendments

Для `source.doc_type=amending_act` сначала прочитай
`docs/EXTRACTION-POLICY.md` — она собрана по размеченным калибровкам и
фиксирует координату, predicate, даты, доказательство и типовые ошибки. Затем
используй `examples/amendments.jsonl` и `examples/calibration_cases.jsonl`.
Проверяй юрисдикцию, реквизиты акта, редакцию нормы, точную координату,
канонический тип изменения и временную согласованность. Автоматическое
совпадение никогда не является юридическим одобрением.

Короткие правила:

- `norm_id` — до пункта/подпункта/абзаца; «строка 11» и имя файла не являются
  правовой координатой.
- «дополнить словами» — `изменена`, «дополнить пунктом/абзацем» — `дополнена`.
- дата изменения может отличаться от общей даты акта (специальный срок
  вступления в силу).
- цитата — из изменяющего акта; сноска консолидированного текста не заменяет её.

## Поиск и локальный корпус

- Скачивание и поиск: `python tools/pravo_scraper.py --query "..." --output ...`
  (или `--published-from/--published-to`, `--eo-number`). Сеть использует только
  этот инструмент; harness остаётся офлайн.
- Уже скачанные акты: `python scripts/run_harness.py extract-documents
  --paths каталог1 каталог2 файл.pdf`. По умолчанию обходятся все субдиректории;
  `--no-recursive` оставляет только верхний уровень.
- Импорт размеченных данных: `python scripts/run_harness.py
  import-calibrations records.jsonl --out ... --insights ...`.
- Аудит структуры и дубликатов: `python scripts/run_harness.py
  audit-calibrations records.jsonl --report docs/DATASET-AUDIT.md`. Предупреждения
  `date_missing_in_evidence` — очередь на проверку, а не автоматическая ошибка.

## Инварианты

- Только стандартная библиотека (pytest — только для тестов).
- Никаких сетевых вызовов; `local-process` — только локальная команда.
- Секреты/токены/email вырезаются (`Redactor`, плейсхолдер `[REDACTED]`).
- `approved` — автоматическое совпадение, не юридическое одобрение.
- Повторы ограничены (`max_rounds`, по умолчанию 3).

## Публикация

- Hugging Face: `lawful-good-project/legal-agent-calibrations`
- Курс: `visualcomments/ip-law-course`

Не коммитить и не пушить без явного указания.
