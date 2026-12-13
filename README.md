# BooksVilla — Student Study & Resource Portal

A **Django** MVT web application designed as a unified student study hub integrating personal productivity tools with external educational APIs.

## Features
- **Authentication & Profile:** User registration, login/logout, and personalized profile summary showing pending homework and to-do tasks.
- **Notes Manager:** Create, view details, and delete personal study notes.
- **Homework Tracker:** Add assignments with subjects and deadlines, toggle completion status, and remove completed items.
- **To-Do List:** Track daily study tasks with completion toggling.
- **External API Integrations:**
  - **Books Search:** Search books via Google Books API (title, description, page count, preview).
  - **YouTube Search:** Search educational videos via YouTube Data API v3.
  - **Wikipedia:** Fetch topic summaries and article links.
  - **Dictionary / Translator:** Multi-language translation via `googletrans`.
  - **Unit Conversion:** Length and mass unit converter.

## Tech Stack
- **Backend:** Python, Django 5.1, SQLite
- **Frontend:** Django Templates, HTML5, CSS3, Bootstrap 4, `django-crispy-forms`
- **Integrations:** Google Books API, YouTube Data API v3, Wikipedia API, Googletrans

## Local Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/piyushp3030h/booksvilla.git
   cd booksvilla
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Configure environment variables (copy `.env.example` to `.env` and set `YOUTUBE_API_KEY` and `SECRET_KEY`).
4. Run migrations and start the server:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```
