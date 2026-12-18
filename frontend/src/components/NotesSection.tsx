import { useState, type FormEvent } from "react";
import { addNote, deleteNote } from "../api/notes";
import { getErrorMessage } from "../api/client";
import type { Note } from "../api/types";
import { formatDateTime } from "../lib/format";

const MAX_LENGTH = 2000;

type Props = {
  applicationId: number;
  notes: Note[];
  onChanged: () => void;
};

export function NotesSection({ applicationId, notes, onChanged }: Props) {
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleAdd(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const body = text.trim();
    if (!body) return;
    setBusy(true);
    setError(null);
    try {
      await addNote(applicationId, body);
      setText("");
      onChanged();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  async function handleDelete(noteId: number) {
    setBusy(true);
    setError(null);
    try {
      await deleteNote(applicationId, noteId);
      onChanged();
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel">
      <h2>Notes</h2>
      <form className="note-form" onSubmit={handleAdd}>
        <textarea
          rows={3}
          value={text}
          maxLength={MAX_LENGTH}
          placeholder="Recruiter name, interview topics, questions to ask…"
          aria-label="New note"
          onChange={(event) => setText(event.target.value)}
        />
        <div className="note-footer">
          <span className="hint">
            {text.length} / {MAX_LENGTH}
          </span>
          <button type="submit" disabled={busy || text.trim() === ""}>
            Add note
          </button>
        </div>
      </form>

      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}

      {notes.length === 0 ? (
        <p className="muted">No notes yet.</p>
      ) : (
        <ul className="notes">
          {notes.map((note) => (
            <li key={note.id} className="note">
              <p className="note-body">{note.body}</p>
              <div className="note-meta">
                <time dateTime={note.created_at}>
                  {formatDateTime(note.created_at)}
                </time>
                <button
                  type="button"
                  className="link"
                  disabled={busy}
                  onClick={() => handleDelete(note.id)}
                >
                  Delete
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}