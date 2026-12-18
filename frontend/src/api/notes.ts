import { request } from "./client";
import type { Note } from "./types";

export function addNote(applicationId: number, body: string): Promise<Note> {
  return request<Note>(`/applications/${applicationId}/notes`, {
    method: "POST",
    json: { body },
  });
}

export function deleteNote(
  applicationId: number,
  noteId: number,
): Promise<void> {
  return request<void>(`/applications/${applicationId}/notes/${noteId}`, {
    method: "DELETE",
  });
}