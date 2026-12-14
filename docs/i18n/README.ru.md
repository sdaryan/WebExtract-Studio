# WebExtract Studio 1.0.0 · Русский

[English](../../README.md) · [LICENSE](../../LICENSE) · [AI](../../ai_plugins/README.md)

## Извлечение данных с разрешённых страниц

В интерфейсе на персидском языке выберите строки статической HTML-таблицы или списка, проверьте поля и сохраните Excel, CSV или JSONL. SQLite фиксирует каждую страницу и исключает дубликаты. Планировщик работает только при открытом приложении.

## Установка и пробный запуск

**1.** Загрузите исходный код из доверенного репозитория и распакуйте архив. Создайте виртуальное окружение Python 3.11 в корне проекта.

```sh
python -m venv .venv
```

**2.** Linux / macOS: `source .venv/bin/activate` · Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

Активируйте окружение, установите закреплённые версии зависимостей и браузер. Для первой загрузки нужен интернет. Укажите новую папку.

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

**3.** Локальный пример даёт три уникальные записи. Первая команда открывает окно. Вторая возобновляет только прерванное задание с исходным проектом и той же папкой.

```sh
python -m webextract.gui
python -m webextract run project.json --out runs/job --resume
```

Соблюдайте ограничения доступа и правила robots. Резервные копии не зашифрованы. Для отправки данных внешним моделям нужно явное разрешение. Проверка Windows не завершена.

> [!WARNING]
> ⚠️ **Отказ от ответственности и коммерческое использование:**
> Это независимый личный проект исключительно для образования, науки и исследований. Коммерческая эксплуатация, промышленное воспроизведение и использование в прибыльных системах требуют предварительного явного письменного разрешения первоначального издателя и владельца исходных материалов. Автор не отвечает за применение вне исследований или неразрешённую коммерциализацию.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
