import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { changeStatus, deleteApplication } from "../api/applications";
import { getErrorMessage } from "../api/client";
import { APPLICATION_STATUSES, type ApplicationStatus } from "../api/types";
import { StatusBadge } from "../components/StatusBadge";
import { useApplication } from "../hooks/useApplication";
import { NotesSection } from "../components/NotesSection";
import { ErrorMessage } from "../components/ErrorMessage";
import {
  STATUS_LABELS,
  formatDate,
  formatDateTime,
  formatSalary,
} from "../lib/format";
import { parseId } from "../lib/params";

export function ApplicationDetailPage() {
  const applicationId = parseId(useParams().id);
  const navigate = useNavigate();
  const { data, error, loading, reload } = useApplication(applicationId);
  const [pendingStatus, setPendingStatus] = useState<ApplicationStatus | null>(
    null,
  );
  const [busy, setBusy] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  if (loading && !data) return <p className="center-note">Loading…</p>;
  if (error || !data) {
    return (
      <ErrorMessage
        message={error ?? "Application not found"}
        backTo={{ to: "/applications", label: "Back to applications" }}
      />
    );
  }
  const application = data;
  const selectedStatus = pendingStatus ?? application.status;
  const salary = formatSalary(application.salary_min, application.salary_max);
  // Only link real web URLs, even though the API already validates this.
  const jobUrl =
    application.job_url && /^https?:\/\//i.test(application.job_url)
      ? application.job_url
      : null;

  async function handleStatusUpdate() {
    if (selectedStatus === application.status) return;
    setBusy(true);
    setActionError(null);
    try {
      await changeStatus(application.id, selectedStatus);
      setPendingStatus(null);
      reload();
    } catch (err) {
      setActionError(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  }

  async function handleDelete() {
    const label = `${application.company} – ${application.role_title}`;
    if (!window.confirm(`Delete ${label}? Its history and notes are deleted too.`)) {
      return;
    }
    setBusy(true);
    setActionError(null);
    try {
      await deleteApplication(application.id);
      navigate("/applications", { replace: true });
    } catch (err) {
      setActionError(getErrorMessage(err));
      setBusy(false);
    }
  }

  return (
    <>
      <p>
        <Link to="/applications">← All applications</Link>
      </p>

      <div className="page-header">
        <div>
          <h1>{application.company}</h1>
          <p className="muted">{application.role_title}</p>
        </div>
        <div className="actions">
          <Link
            to={`/applications/${application.id}/edit`}
            className="button secondary"
          >
            Edit
          </Link>
          <button
            type="button"
            className="danger"
            onClick={handleDelete}
            disabled={busy}
          >
            Delete
          </button>
        </div>
      </div>

      {actionError && (
        <p className="error" role="alert">
          {actionError}
        </p>
      )}

      <section className="panel status-panel">
        <div>
          <span className="muted">Current status</span>
          <div>
            <StatusBadge status={application.status} />
          </div>
        </div>
        <div className="status-change">
          <select
            aria-label="New status"
            value={selectedStatus}
            disabled={busy}
            onChange={(event) =>
              setPendingStatus(
                APPLICATION_STATUSES.find(
                  (value) => value === event.target.value,
                ) ?? null,
              )
            }
          >
            {APPLICATION_STATUSES.map((value) => (
              <option key={value} value={value}>
                {STATUS_LABELS[value]}
              </option>
            ))}
          </select>
          <button
            type="button"
            onClick={handleStatusUpdate}
            disabled={busy || selectedStatus === application.status}
          >
            Update status
          </button>
        </div>
      </section>

      <section className="panel">
        <h2>Details</h2>
        <dl className="details">
          <div>
            <dt>Applied</dt>
            <dd>{formatDate(application.applied_date)}</dd>
          </div>
          <div>
            <dt>Interview</dt>
            <dd>
              {application.interview_date
                ? formatDateTime(application.interview_date)
                : "—"}
            </dd>
          </div>
          <div>
            <dt>Source</dt>
            <dd>{application.source ?? "—"}</dd>
          </div>
          <div>
            <dt>Location</dt>
            <dd>{application.location ?? "—"}</dd>
          </div>
          <div>
            <dt>Salary</dt>
            <dd>{salary ?? "—"}</dd>
          </div>
          <div>
            <dt>Job post</dt>
            <dd>
              {jobUrl ? (
                <a href={jobUrl} target="_blank" rel="noopener noreferrer">
                  Open link
                </a>
              ) : (
                "—"
              )}
            </dd>
          </div>
        </dl>
      </section>

      <NotesSection
        applicationId={application.id}
        notes={application.notes}
        onChanged={reload}
      />
      <section className="panel">
        <h2>Status history</h2>
        <ol className="timeline">
          {[...application.history].reverse().map((entry) => (
            <li key={entry.id}>
              <span>
                {entry.from_status ? (
                  <>
                    <StatusBadge status={entry.from_status} /> →{" "}
                  </>
                ) : (
                  "Added as "
                )}
                <StatusBadge status={entry.to_status} />
              </span>
              <time className="muted" dateTime={entry.changed_at}>
                {formatDateTime(entry.changed_at)}
              </time>
            </li>
          ))}
        </ol>
      </section>
    </>
  );
}