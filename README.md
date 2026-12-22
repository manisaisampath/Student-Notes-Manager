# Student Notes Manager

A beginner-friendly Flask web application for adding, viewing, and deleting student notes. Notes are stored in memory, so they are cleared whenever the application restarts.

## Run locally

1. Create and activate a virtual environment (optional if `.venv` already exists):

   ```bash
   python -m venv .venv
   .venv\Scripts\activate       # Windows
   source .venv/bin/activate     # macOS/Linux
   ```

2. Install the dependency:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the application:

   ```bash
   python app.py
   ```

4. Open http://127.0.0.1:5000 in a browser.

## Features

- Add notes with a title and description.
- View all saved notes, with newest notes shown first.
- Delete individual notes.
- Basic validation prevents empty titles or descriptions.

## Project structure

```text
app.py                 Flask routes and application logic
notes.py               In-memory note management functions
templates/index.html   Application page
static/style.css       Responsive styling
requirements.txt       Python dependencies
```
