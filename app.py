from flask import Flask, flash, redirect, render_template, request, url_for

from notes import (
    add_note,
    delete_note,
    get_note,
    get_notes,
    search_notes,
    update_note,
)


app = Flask(__name__)
app.config["SECRET_KEY"] = "student-notes-manager-dev-key"

MAX_TITLE_LENGTH = 120
MAX_DESCRIPTION_LENGTH = 2000


def _validate_note_input(form):
    """Extract and validate note title and description from form data."""
    title = form.get("title", "").strip()
    description = form.get("description", "").strip()

    if not title or not description:
        return None, None, "Please provide both a title and a description."

    if len(title) > MAX_TITLE_LENGTH or len(description) > MAX_DESCRIPTION_LENGTH:
        return (
            None,
            None,
            f"Title must be at most {MAX_TITLE_LENGTH} characters and description at most {MAX_DESCRIPTION_LENGTH} characters.",
        )

    return title, description, None

@app.route("/", methods=["GET"])
def index():
    """Show notes, support searching and editing."""
    query = request.args.get("q", "").strip()

    edit_id = request.args.get("edit", type=int)
    editing_note = None

    if edit_id is not None:
        editing_note = get_note(edit_id)

        if editing_note is None:
            flash("That note could not be found.", "error")

    elif "edit" in request.args and request.args.get("edit", "").strip():
        flash("That note could not be found.", "error")

    notes = search_notes(query) if query else get_notes()

    return render_template(
        "index.html",
        notes=notes,
        query=query,
        editing_note=editing_note,
    )

@app.route("/notes", methods=["POST"])
def create_note():
    """Validate and save a new note, then return to the home page."""
    title, description, error = _validate_note_input(request.form)
    if error:
        flash(error, "error")
        return redirect(url_for("index"))

    add_note(title, description)
    flash("Note added successfully.", "success")
    return redirect(url_for("index"))


@app.route("/notes/<int:note_id>/edit", methods=["POST"])
def edit_note(note_id):
    """Validate and update an existing note, then return to the home page."""
    if get_note(note_id) is None:
        flash("That note could not be found.", "error")
        return redirect(url_for("index"))

    title, description, error = _validate_note_input(request.form)
    if error:
        flash(error, "error")
        return redirect(url_for("index", edit=note_id))

    update_note(note_id, title, description)
    flash("Note updated successfully.", "success")
    return redirect(url_for("index"))


@app.route("/notes/<int:note_id>/delete", methods=["POST"])
def remove_note(note_id):
    """Delete one note and return to the home page."""
    if delete_note(note_id):
        flash("Note deleted.", "success")
    else:
        flash("That note could not be found.", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
