import { request } from "./client";
import type {
  Application,
  ApplicationDetail,
  ApplicationInput,
  ApplicationList,
  ApplicationStatus,
  SortOption,
} from "./types";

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

export function createApplication(input: ApplicationInput): Promise<Application> {
  return request<Application>("/applications", { method: "POST", json: input });
}

export function getApplication(id: number): Promise<ApplicationDetail> {
  return request<ApplicationDetail>(`/applications/${id}`);
}

export function updateApplication(
  id: number,
  input: ApplicationInput,
): Promise<Application> {
  return request<Application>(`/applications/${id}`, {
    method: "PATCH",
    json: input,
  });
}

export function changeStatus(
  id: number,
  status: ApplicationStatus,
): Promise<ApplicationDetail> {
  return request<ApplicationDetail>(`/applications/${id}/status`, {
    method: "PATCH",
    json: { status },
  });
}

export function deleteApplication(id: number): Promise<void> {
  return request<void>(`/applications/${id}`, { method: "DELETE" });
}