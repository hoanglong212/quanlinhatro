import { request } from "./client";

export function listTenants(token) {
  return request({ url: "/users/tenants", method: "GET", token });
}
