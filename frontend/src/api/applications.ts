import { request } from "./client";
import type { ApplicationList, ApplicationStatus, SortOption } from "./types";

export type ListParams = {
  page: number;
  pageSize: number;
  sort: SortOption;
  status?: ApplicationStatus;
  q?: string;
  fromDate?: string;
  toDate?: string;
};

export function listApplications(params: ListParams): Promise<ApplicationList> {
  const query = new URLSearchParams({
    page: String(params.page),
    page_size: String(params.pageSize),
    sort: params.sort,
  });
  if (params.status) query.set("status", params.status);
  if (params.q) query.set("q", params.q);
  if (params.fromDate) query.set("from_date", params.fromDate);
  if (params.toDate) query.set("to_date", params.toDate);
  return request<ApplicationList>(`/applications?${query.toString()}`);
}