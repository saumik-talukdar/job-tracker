export type User = {
  id: number;
  email: string;
  full_name: string;
  created_at: string;
};

export type Token = {
  access_token: string;
  token_type: string;
};

export const APPLICATION_STATUSES = [
  "applied",
  "interview",
  "offer",
  "rejected",
  "withdrawn",
] as const;

export type ApplicationStatus = (typeof APPLICATION_STATUSES)[number];

export type SortOption =
  | "applied_date"
  | "-applied_date"
  | "company"
  | "-company";

export type Application = {
  id: number;
  company: string;
  role_title: string;
  status: ApplicationStatus;
  job_url: string | null;
  location: string | null;
  source: string | null;
  salary_min: number | null;
  salary_max: number | null;
  applied_date: string; // YYYY-MM-DD
  interview_date: string | null; // ISO timestamp
  created_at: string;
  updated_at: string;
};

export type ApplicationList = {
  items: Application[];
  total: number;
  page: number;
  page_size: number;
};