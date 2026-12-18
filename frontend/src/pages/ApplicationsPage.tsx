import { Link, useSearchParams } from "react-router-dom";
import { useCallback, useState, type ReactNode } from "react";
import { listApplications } from "../api/applications";
import {
  APPLICATION_STATUSES,
  type ApplicationStatus,
  type SortOption,
} from "../api/types";
import { DebouncedInput } from "../components/DebouncedInput";
import { StatusBadge } from "../components/StatusBadge";
import { EmptyState } from "../components/EmptyState";
import { ErrorMessage } from "../components/ErrorMessage";
import { useFetch } from "../hooks/useFetch";
import { STATUS_LABELS, formatDate, formatDateTime } from "../lib/format";

const PAGE_SIZE = 10;

const SORT_OPTIONS: { value: SortOption; label: string }[] = [
  { value: "-applied_date", label: "Newest first" },
  { value: "applied_date", label: "Oldest first" },
  { value: "company", label: "Company A–Z" },
  { value: "-company", label: "Company Z–A" },
];

export function ApplicationsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [clearCount, setClearCount] = useState(0);

  // The URL is the single source of truth for filters.
  const page = Math.max(
    1,
    Number.parseInt(searchParams.get("page") ?? "", 10) || 1,
  );
  const statusParam = searchParams.get("status");
  const status: ApplicationStatus | undefined = APPLICATION_STATUSES.find(
    (value) => value === statusParam,
  );
  const sortParam = searchParams.get("sort");
  const sort: SortOption =
    SORT_OPTIONS.find((option) => option.value === sortParam)?.value ??
    "-applied_date";
  const q = searchParams.get("q") ?? "";
  const fromDate = searchParams.get("from") ?? "";
  const toDate = searchParams.get("to") ?? "";
  const hasFilters = Boolean(q || status || fromDate || toDate);

  const updateParams = useCallback(
    (
      changes: Record<string, string>,
      options: { keepPage?: boolean; replace?: boolean } = {},
    ) => {
      setSearchParams(
        (previous) => {
          const next = new URLSearchParams(previous);
          for (const [key, value] of Object.entries(changes)) {
            if (value) next.set(key, value);
            else next.delete(key);
          }
          // Any filter change goes back to page 1.
          if (!options.keepPage) next.delete("page");
          return next;
        },
        { replace: options.replace ?? true },
      );
    },
    [setSearchParams],
  );

  const commitQuery = useCallback(
    (value: string) => updateParams({ q: value }),
    [updateParams],
  );

  function goToPage(next: number) {
    updateParams(
      { page: next > 1 ? String(next) : "" },
      { keepPage: true, replace: false }, // paging adds history entries, so Back works
    );
  }

  function clearFilters() {
    setClearCount((count) => count + 1); // remounts the search box, emptying it
    setSearchParams({}, { replace: true });
  }

  const { data, error, loading, reload } = useFetch(
    JSON.stringify([page, status, sort, q, fromDate, toDate]),
    () =>
      listApplications({
        page,
        pageSize: PAGE_SIZE,
        status,
        sort,
        q,
        fromDate,
        toDate,
      }),
  );

  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;

  let emptyState: ReactNode = null;
  if (data && data.items.length === 0) {
    if (data.total > 0) {
      // A filter or deletion left this page past the end.
      emptyState = (
        <EmptyState
          title="This page is empty"
          action={
            <button type="button" onClick={() => goToPage(1)}>
              Go to the first page
            </button>
          }
        >
          There are no applications on page {page}.
        </EmptyState>
      );
    } else if (hasFilters) {
      emptyState = (
        <EmptyState
          title="No applications match your filters"
          action={
            <button type="button" onClick={clearFilters}>
              Clear filters
            </button>
          }
        >
          Try a different search or a wider date range.
        </EmptyState>
      );
    } else {
      emptyState = (
        <EmptyState
          title="No applications yet"
          action={
            <Link to="/applications/new" className="button">
              Add your first application
            </Link>
          }
        >
          Track every job you apply for, from first submission to offer.
        </EmptyState>
      );
    }
  }

  return (
    <>
      <div className="page-header">
        <h1>Applications</h1>
        <Link to="/applications/new" className="button">
          + Add application
        </Link>
      </div>

      <form
        className="filters panel"
        onSubmit={(event) => event.preventDefault()}
      >
        <label className="grow">
          Search
          <DebouncedInput
            key={clearCount}
            type="search"
            placeholder="Company or role"
            value={q}
            onCommit={commitQuery}
          />
        </label>
        <label>
          Status
          <select
            value={status ?? ""}
            onChange={(event) => updateParams({ status: event.target.value })}
          >
            <option value="">All</option>
            {APPLICATION_STATUSES.map((value) => (
              <option key={value} value={value}>
                {STATUS_LABELS[value]}
              </option>
            ))}
          </select>
        </label>
        <label>
          From
          <input
            type="date"
            value={fromDate}
            max={toDate || undefined}
            onChange={(event) => updateParams({ from: event.target.value })}
          />
        </label>
        <label>
          To
          <input
            type="date"
            value={toDate}
            min={fromDate || undefined}
            onChange={(event) => updateParams({ to: event.target.value })}
          />
        </label>
        <label>
          Sort
          <select
            value={sort}
            onChange={(event) => updateParams({ sort: event.target.value })}
          >
            {SORT_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </label>
        {hasFilters && (
          <button type="button" className="secondary" onClick={clearFilters}>
            Clear
          </button>
        )}
      </form>

      {error && <ErrorMessage message={error} onRetry={reload} />}
      {!data && loading && <p className="center-note">Loading…</p>}
      {emptyState}
      {data && data.items.length > 0 && (
        <>
          <div
            className={`panel table-wrap${loading ? " dim" : ""}`}
            aria-busy={loading}
          >
            <table className="table">
              <thead>
                <tr>
                  <th>Company</th>
                  <th>Status</th>
                  <th>Applied</th>
                  <th>Interview</th>
                  <th>Source</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((application) => (
                  <tr key={application.id}>
                    <td>
                      <Link
                        to={`/applications/${application.id}`}
                        className="row-title"
                      >
                        {application.company}
                      </Link>
                      <div className="muted">{application.role_title}</div>
                    </td>
                    <td>
                      <StatusBadge status={application.status} />
                    </td>
                    <td>{formatDate(application.applied_date)}</td>
                    <td>
                      {application.interview_date
                        ? formatDateTime(application.interview_date)
                        : "—"}
                    </td>
                    <td>{application.source ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="pagination">
            <span className="muted">
              {data.total} {data.total === 1 ? "application" : "applications"}
            </span>
            <div className="pager">
              <button
                type="button"
                className="secondary"
                disabled={page <= 1}
                onClick={() => goToPage(page - 1)}
              >
                Previous
              </button>
              <span>
                Page {page} of {totalPages}
              </span>
              <button
                type="button"
                className="secondary"
                disabled={page >= totalPages}
                onClick={() => goToPage(page + 1)}
              >
                Next
              </button>
            </div>
          </div>
        </>
      )}
    </>
  );
}