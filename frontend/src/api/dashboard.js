import { request } from "./client";

export function getDashboardSummary(month, token) {
  return request({
    url: "/dashboard/summary",
    method: "GET",
    params: { month },
    token,
  });
}
