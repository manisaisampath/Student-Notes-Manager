from flask import Flask, flash, redirect, render_template, request, url_for

from notes import add_note, delete_note, get_notes, search_notes


app = Flask(__name__)
app.config["SECRET_KEY"] = "student-notes-manager-dev-key"


@app.route("/", methods=["GET"])
def index():
    """Show the note form and saved notes, optionally filtered by search query."""
    query = request.args.get("q", "").strip()
    notes = search_notes(query) if query else get_notes()
    return render_template("index.html", notes=notes, query=query)


@app.route("/notes", methods=["POST"])
def create_note():
    """Validate and save a new note, then return to the home page."""
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()

    if not title or not description:
        flash("Please provide both a title and a description.", "error")
        return redirect(url_for("index"))

    add_note(title, description)
    flash("Note added successfully.", "success")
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
