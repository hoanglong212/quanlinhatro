import { request } from "./client";

export function registerUser(formData) {
  return request({
    url: "/auth/register",
    method: "POST",
    data: formData,
  });
}

export function loginUser(credentials) {
  return request({
    url: "/auth/login",
    method: "POST",
    data: credentials,
  });
}

export function getProfile(token) {
  return request({
    url: "/auth/me",
    method: "GET",
    token,
  });
}
