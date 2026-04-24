import { request } from "./client";

export function listMeterReadings(token) {
  return request({ url: "/meter-readings", method: "GET", token });
}

export function listMeterReadingsForRoom(roomId, token) {
  return request({ url: `/meter-readings/room/${roomId}`, method: "GET", token });
}

export function getMeterReading(readingId, token) {
  return request({ url: `/meter-readings/${readingId}`, method: "GET", token });
}

export function createMeterReading(payload, token) {
  return request({ url: "/meter-readings", method: "POST", data: payload, token });
}

export function updateMeterReading(readingId, payload, token) {
  return request({ url: `/meter-readings/${readingId}`, method: "PUT", data: payload, token });
}

export function deleteMeterReading(readingId, token) {
  return request({ url: `/meter-readings/${readingId}`, method: "DELETE", token });
}
