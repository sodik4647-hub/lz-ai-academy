<div align="center">

# LZ AI Academy

**A practical, Russian-language learning platform for AI, Codex, web development, and Telegram Mini Apps.**

[Open the Academy](https://lz-ai-academy.lizwel.chatgpt.site/) · [Download the complete source](LZ-AI-Academy-Source.zip) · [Local setup](#run-locally)

</div>

LZ AI Academy brings lessons, practice, and project planning into one responsive learning space. It is designed to help learners move from understanding AI tools to building and presenting their own projects.

> The course and interface are in Russian. This repository description is in English.

## Inside the Academy

- **34 lessons across six learning tracks**, with explanations, tasks, quizzes, notes, and suggested resources.
- **Six practical missions** covering projects such as a portfolio and a freelance assistant.
- A prompt builder, a rough token and API-cost estimator, and freelance project calculators.
- Search, a study timer, light and dark themes, and progress export and import.
- A 3D interactive AI core and a responsive interface with Telegram Mini App support.
- Separate hands-on labs for a booking Mini App, a freelance assistant workflow, and a React / Next.js example.

The practice assistant is a local simulation, not a live AI model. The learning material is original and links to external sources; the Academy is not an official course, certification program, or complete translation of those sources. Course duration estimates are approximate.

## Open the Academy

Visit **[lz-ai-academy.lizwel.chatgpt.site](https://lz-ai-academy.lizwel.chatgpt.site/)**. No account is required for the static learning interface. Progress and notes are stored in the browser's local storage; use Settings to export a backup. Storage is specific to the browser and site address, and clearing site data can remove progress.

## Run locally

Download the complete source archive from this repository and extract it. It contains the editable website, media, learning labs, and tests. Start a local HTTP server from the `source` directory:

```sh
cd lz-academy-source/source
python3 -m http.server 8000
```

Open <http://localhost:8000>. Use HTTP instead of opening the file directly: the 3D viewer loads JavaScript modules and GLB assets. The Telegram integration loads the official Telegram Web App script when available; the site also runs in a normal browser.

## Source and build

The archive contains:

```text
source/     Website template, lesson content, styles, JavaScript, assets, and documentation
labs/       Booking, freelance assistant, and React / Next.js examples
tests/      Website unit and integration tests
```

After editing files in `source/`, rebuild its `index.html`:

```sh
cd source
python3 build.py
```

The script also packages the labs for download from the site. To publish the generated site, serve `source/index.html` together with `source/assets/` and `source/docs/`, preserving their relative paths. For the website tests, run `node --test tests/*.test.mjs` from the extracted archive's root. The labs require Node.js 22.18 or newer; see `labs/README.md` for setup, tests, and important limitations.

The booking lab is for local learning. Its demo mode uses synthetic authentication and must not be used as production authentication. A real Telegram deployment requires a separately configured bot and server. Physical-device testing of Telegram WebViews remains necessary.

## Credits and scope

The Academy references materials from OpenAI, Microsoft, Learn Prompting, Hugging Face, Telegram, OWASP, and other original sources. Links and attribution are included in the Academy. Features that call commercial APIs externally may incur provider charges; the static course itself does not provide a hosted AI backend.

---

# LZ AI Academy — на русском

**Практическая русскоязычная учебная платформа по ИИ, Codex, веб-разработке и Telegram Mini Apps.**

[Открыть Академию](https://lz-ai-academy.lizwel.chatgpt.site/) · [Скачать полный исходный код](LZ-AI-Academy-Source.zip) · [Локальный запуск](#локальный-запуск)

LZ AI Academy объединяет уроки, практику и планирование проектов в одном адаптивном учебном пространстве. Платформа помогает перейти от понимания инструментов ИИ к созданию и представлению собственных проектов.

> Курс и интерфейс представлены на русском языке. Описание репозитория выше — на английском.

## Что есть в Академии

- **34 урока по шести направлениям** с объяснениями, заданиями, тестами, заметками и рекомендуемыми материалами.
- **Шесть практических миссий**, включая создание портфолио и помощника для фриланса.
- Конструктор промптов, приблизительная оценка количества токенов и стоимости API, а также калькуляторы для фриланс-проектов.
- Поиск, учебный таймер, светлая и тёмная темы, экспорт и импорт прогресса.
- Интерактивное 3D-ядро ИИ и адаптивный интерфейс с поддержкой Telegram Mini App.
- Отдельные практические лаборатории: Mini App для записи, рабочий процесс помощника для фриланса и пример на React / Next.js.

Учебный помощник — это локальная имитация, а не работающая модель ИИ. Учебные материалы являются авторскими и содержат ссылки на внешние источники; Академия не является официальным курсом, программой сертификации или полным переводом этих источников. Указанная продолжительность обучения приблизительна.

## Мини-практика: заявка из переписки

Понадобится только чат с ИИ. Скопируйте запрос и проверьте, отличает ли модель предложенную дату от согласованной.

```text
Извлеки данные заявки. Верни три поля: услуга, дата, статус.
Если клиент не подтвердил дату, укажи «не согласована».
Не добавляй сведений, которых нет в переписке.

Клиент: Хочу записаться на съёмку.
Студия: Можем 18 декабря в 15:00.
Клиент: Проверю расписание и отпишусь.
```

**Самопроверка:** услуга: съёмка; дата: не согласована; статус: ждём подтверждения клиента.

Теперь замените последнее сообщение на «Да, 18 декабря в 15:00 подходит» и повторите запрос. В новом ответе дата должна появиться, а статус измениться на «подтверждено».

## Открыть Академию

Перейдите на **[lz-ai-academy.lizwel.chatgpt.site](https://lz-ai-academy.lizwel.chatgpt.site/)**. Для работы со статическим учебным интерфейсом учётная запись не нужна. Прогресс и заметки хранятся в локальном хранилище браузера; резервную копию можно экспортировать в настройках. Хранилище привязано к браузеру и адресу сайта, поэтому очистка данных сайта может удалить прогресс.

## Локальный запуск

Скачайте из этого репозитория архив с полным исходным кодом и распакуйте его. В нём находятся редактируемый сайт, медиафайлы, учебные лаборатории и тесты. Запустите локальный HTTP-сервер из папки `source`:

```sh
cd lz-academy-source/source
python3 -m http.server 8000
```

Откройте <http://localhost:8000>. Используйте HTTP вместо прямого открытия файла: 3D-просмотрщик загружает JavaScript-модули и модели GLB. Интеграция с Telegram загружает официальный скрипт Telegram Web App, когда он доступен; сайт также работает в обычном браузере.

## Исходный код и сборка

В архиве находятся:

```text
source/     Шаблон сайта, содержание уроков, стили, JavaScript, ресурсы и документация
labs/       Примеры приложения для записи, помощника для фриланса и React / Next.js
tests/      Модульные и интеграционные тесты сайта
```

После изменения файлов в `source/` пересоберите `index.html`:

```sh
cd source
python3 build.py
```

Скрипт также упаковывает лаборатории для скачивания с сайта. Чтобы опубликовать собранный сайт, разместите `source/index.html` вместе с `source/assets/` и `source/docs/`, сохранив их относительные пути. Для проверки сайта выполните `node --test tests/*.test.mjs` из корня распакованного архива. Для лабораторий требуется Node.js 22.18 или новее; инструкции по настройке, тестам и важным ограничениям находятся в `labs/README.md`.

Лаборатория записи предназначена для локального обучения. В демонстрационном режиме используется синтетическая аутентификация, которую нельзя применять в рабочей версии. Для настоящего развёртывания в Telegram необходимы отдельно настроенные бот и сервер. Проверка Telegram WebView на физических устройствах по-прежнему необходима.

## Источники и границы проекта

Академия ссылается на материалы OpenAI, Microsoft, Learn Prompting, Hugging Face, Telegram, OWASP и другие первоисточники. Ссылки и указание авторства приведены в Академии. За функции, которые обращаются к коммерческим API за пределами сайта, провайдеры могут взимать плату; сам статический курс не предоставляет размещённый сервер ИИ.
