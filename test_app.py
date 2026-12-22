"""Automated tests for Student Notes Manager."""

import unittest

import app as flask_app
import notes


class StudentNotesManagerTests(unittest.TestCase):
    """Test note creation, viewing, editing, validation, and deletion."""

    def setUp(self):
        notes._notes.clear()
        notes._next_id = 1
        flask_app.app.config["TESTING"] = True
        self.client = flask_app.app.test_client()

    def test_index_empty(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No notes yet. Add your first note above.", response.data)

    def test_create_and_list_note(self):
        response = self.client.post(
            "/notes",
            data={"title": "Biology", "description": "Cell structure notes"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Note added successfully.", response.data)
        self.assertIn(b"Biology", response.data)
        self.assertIn(b"Cell structure notes", response.data)

    def test_create_note_validation(self):
        response = self.client.post(
            "/notes",
            data={"title": "   ", "description": "Missing title"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Please provide both a title and a description.", response.data)
        self.assertEqual(len(notes.get_notes()), 0)

    def test_open_edit_mode(self):
        created = notes.add_note("Chemistry", "Periodic table")
        response = self.client.get(f"/?edit={created['id']}")
        self.assertEqual(response.status_code, 200)
        self.assertIn(f'/notes/{created["id"]}/edit'.encode(), response.data)
        self.assertIn(b'value="Chemistry"', response.data)
        self.assertIn(b">Periodic table</textarea>", response.data)
        self.assertIn(b">Save</button>", response.data)
        self.assertIn(b">Cancel</a>", response.data)

    def test_open_edit_mode_not_found(self):
        for query in ("999", "abc"):
            response = self.client.get(f"/?edit={query}", follow_redirects=True)
            self.assertEqual(response.status_code, 200)
            self.assertIn(b"That note could not be found.", response.data)

    def test_edit_note_success_and_persistence(self):
        created = notes.add_note("Old Title", "Old Description")
        response = self.client.post(
            f"/notes/{created['id']}/edit",
            data={"title": "  New Title  ", "description": "  New Description  "},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Note updated successfully.", response.data)
        self.assertIn(b"New Title", response.data)
        self.assertIn(b"New Description", response.data)
        self.assertNotIn(b"Old Title", response.data)

        # Simulate refreshing the page after saving
        refresh_response = self.client.get("/")
        self.assertEqual(refresh_response.status_code, 200)
        self.assertIn(b"New Title", refresh_response.data)
        self.assertIn(b"New Description", refresh_response.data)

    def test_cancel_edit_preserves_original_note(self):
        created = notes.add_note("Physics", "Newton laws")
        edit_page = self.client.get(f"/?edit={created['id']}")
        self.assertEqual(edit_page.status_code, 200)

        cancel_response = self.client.get("/")
        self.assertEqual(cancel_response.status_code, 200)
        self.assertIn(b"Physics", cancel_response.data)
        self.assertIn(b"Newton laws", cancel_response.data)
        self.assertNotIn(b'class="edit-note-form"', cancel_response.data)

    def test_edit_note_validation_empty_and_length(self):
        created = notes.add_note("History", "World War II")

        empty_response = self.client.post(
            f"/notes/{created['id']}/edit",
            data={"title": "", "description": "Updated"},
            follow_redirects=True,
        )
        self.assertEqual(empty_response.status_code, 200)
        self.assertIn(b"Please provide both a title and a description.", empty_response.data)
        self.assertIn(b'class="edit-note-form"', empty_response.data)
        self.assertEqual(notes.get_note(created["id"])["title"], "History")

        too_long_response = self.client.post(
            f"/notes/{created['id']}/edit",
            data={"title": "A" * 121, "description": "Updated"},
            follow_redirects=True,
        )
        self.assertEqual(too_long_response.status_code, 200)
        self.assertIn(b"Title must be at most 120 characters", too_long_response.data)
        self.assertEqual(notes.get_note(created["id"])["title"], "History")

    def test_edit_note_not_found(self):
        response = self.client.post(
            "/notes/999/edit",
            data={"title": "Title", "description": "Description"},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"That note could not be found.", response.data)

    def test_delete_note_still_works(self):
        created = notes.add_note("Math", "Calculus")
        response = self.client.post(
            f"/notes/{created['id']}/delete",
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Note deleted.", response.data)
        self.assertEqual(len(notes.get_notes()), 0)

        missing_response = self.client.post(
            "/notes/999/delete",
            follow_redirects=True,
        )
        self.assertEqual(missing_response.status_code, 200)
        self.assertIn(b"That note could not be found.", missing_response.data)


if __name__ == "__main__":
    unittest.main()
