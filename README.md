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
