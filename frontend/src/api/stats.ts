import { request } from "./client";
import type { MonthlyCount, StatusSummary, UpcomingInterview } from "./types";

export function getSummary(): Promise<StatusSummary> {
  return request<StatusSummary>("/stats/summary");
}

export function getMonthly(): Promise<MonthlyCount[]> {
  return request<MonthlyCount[]>("/stats/monthly");
}

export function getUpcoming(): Promise<UpcomingInterview[]> {
  return request<UpcomingInterview[]>("/stats/upcoming");
}