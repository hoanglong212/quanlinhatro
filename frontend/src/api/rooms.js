import { request } from "./client";

export function listRooms(token) {
  return request({ url: "/rooms", method: "GET", token });
}

export function getRoom(roomId, token) {
  return request({ url: `/rooms/${roomId}`, method: "GET", token });
}

export function createRoom(payload, token) {
  return request({ url: "/rooms", method: "POST", data: payload, token });
}

export function updateRoom(roomId, payload, token) {
  return request({ url: `/rooms/${roomId}`, method: "PUT", data: payload, token });
}

export function deleteRoom(roomId, token) {
  return request({ url: `/rooms/${roomId}`, method: "DELETE", token });
}
