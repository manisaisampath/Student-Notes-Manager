"""In-memory note management for the Student Notes Manager."""


_notes = []
_next_id = 1


def add_note(title, description):
    """Add a note and return the new note dictionary."""
    global _next_id

    note = {"id": _next_id, "title": title, "description": description}
    _notes.append(note)
    _next_id += 1
    return note


def get_notes():
    """Return all saved notes, newest first."""
    return list(reversed(_notes))


def delete_note(note_id):
    """Delete a note by ID and return whether a note was removed."""
    for index, note in enumerate(_notes):
        if note["id"] == note_id:
            del _notes[index]
            return True
    return False
