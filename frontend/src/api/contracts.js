import { request } from "./client";

export function listContracts(token) {
  return request({ url: "/contracts", method: "GET", token });
}

export function getContract(contractId, token) {
  return request({ url: `/contracts/${contractId}`, method: "GET", token });
}

export function createContract(payload, token) {
  return request({ url: "/contracts", method: "POST", data: payload, token });
}

export function updateContract(contractId, payload, token) {
  return request({ url: `/contracts/${contractId}`, method: "PUT", data: payload, token });
}

export function deleteContract(contractId, token) {
  return request({ url: `/contracts/${contractId}`, method: "DELETE", token });
}
