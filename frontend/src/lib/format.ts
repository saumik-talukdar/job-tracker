import type { ApplicationStatus } from "../api/types";

export const STATUS_LABELS: Record<ApplicationStatus, string> = {
  applied: "Applied",
  interview: "Interview",
  offer: "Offer",
  rejected: "Rejected",
  withdrawn: "Withdrawn",
};

/** Formats a date-only string like "2026-12-18" without time-zone shifts. */
export function formatDate(value: string): string {
  const [year, month, day] = value.split("-").map(Number);
  return new Date(year, month - 1, day).toLocaleDateString(undefined, {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

export function formatDateTime(value: string): string {
  return new Date(value).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

const pad = (value: number) => String(value).padStart(2, "0");

/** Today as YYYY-MM-DD in the browser's time zone (for <input type="date">). */
export function todayLocal(): string {
  const now = new Date();
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

/** Converts an ISO timestamp to the format <input type="datetime-local"> needs. */
export function toDateTimeLocal(value: string): string {
  const date = new Date(value);
  return (
    `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}` +
    `T${pad(date.getHours())}:${pad(date.getMinutes())}`
  );
}
export function formatSalary(
  min: number | null,
  max: number | null,
): string | null {
  const format = (value: number) => value.toLocaleString("en-US");
  if (min !== null && max !== null) {
    return min === max
      ? `${format(min)} BDT / month`
      : `${format(min)} – ${format(max)} BDT / month`;
  }
  if (min !== null) return `From ${format(min)} BDT / month`;
  if (max !== null) return `Up to ${format(max)} BDT / month`;
  return null;
}