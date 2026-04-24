import { request } from "./client";

export function listMaintenanceNotes(token) {
  return request({ url: "/maintenance-notes", method: "GET", token });
}

export function getMaintenanceNote(noteId, token) {
  return request({ url: `/maintenance-notes/${noteId}`, method: "GET", token });
}

export function createMaintenanceNote(payload, token) {
  return request({ url: "/maintenance-notes", method: "POST", data: payload, token });
}

export function updateMaintenanceNote(noteId, payload, token) {
  return request({ url: `/maintenance-notes/${noteId}`, method: "PUT", data: payload, token });
}

export function deleteMaintenanceNote(noteId, token) {
  return request({ url: `/maintenance-notes/${noteId}`, method: "DELETE", token });
}
