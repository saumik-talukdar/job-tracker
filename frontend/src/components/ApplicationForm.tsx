import { useState, type ChangeEvent, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { getErrorMessage } from "../api/client";
import {
  APPLICATION_STATUSES,
  type ApplicationDetail,
  type ApplicationInput,
  type ApplicationStatus,
} from "../api/types";
import { STATUS_LABELS, toDateTimeLocal, todayLocal } from "../lib/format";

type FormValues = {
  company: string;
  role_title: string;
  status: ApplicationStatus;
  job_url: string;
  location: string;
  source: string;
  salary_min: string;
  salary_max: string;
  applied_date: string;
  interview_date: string;
};

type TextField = Exclude<keyof FormValues, "status">;

type Props = {
  initial?: ApplicationDetail;
  submitLabel: string;
  cancelTo: string;
  onSubmit: (input: ApplicationInput) => Promise<void>;
};

function initialValues(initial?: ApplicationDetail): FormValues {
  return {
    company: initial?.company ?? "",
    role_title: initial?.role_title ?? "",
    status: initial?.status ?? "applied",
    job_url: initial?.job_url ?? "",
    location: initial?.location ?? "",
    source: initial?.source ?? "",
    salary_min: initial?.salary_min?.toString() ?? "",
    salary_max: initial?.salary_max?.toString() ?? "",
    applied_date: initial?.applied_date ?? todayLocal(),
    interview_date: initial?.interview_date
      ? toDateTimeLocal(initial.interview_date)
      : "",
  };
}

function toNumber(value: string): number | null {
  if (value.trim() === "") return null;
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

function emptyToNull(value: string): string | null {
  const trimmed = value.trim();
  return trimmed === "" ? null : trimmed;
}

export function ApplicationForm({
  initial,
  submitLabel,
  cancelTo,
  onSubmit,
}: Props) {
  const [values, setValues] = useState<FormValues>(() => initialValues(initial));
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  // Props for a controlled text-like input bound to one field.
  function bind(name: TextField) {
    return {
      value: values[name],
      onChange: (event: ChangeEvent<HTMLInputElement>) =>
        setValues((current) => ({ ...current, [name]: event.target.value })),
    };
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);

    const salaryMin = toNumber(values.salary_min);
    const salaryMax = toNumber(values.salary_max);
    if (salaryMin !== null && salaryMax !== null && salaryMin > salaryMax) {
      setError("Minimum salary cannot be higher than the maximum.");
      return;
    }

    const input: ApplicationInput = {
      company: values.company.trim(),
      role_title: values.role_title.trim(),
      job_url: emptyToNull(values.job_url),
      location: emptyToNull(values.location),
      source: emptyToNull(values.source),
      salary_min: salaryMin,
      salary_max: salaryMax,
      applied_date: values.applied_date,
      // The picker gives local time with no offset; send a real UTC instant.
      interview_date: values.interview_date
        ? new Date(values.interview_date).toISOString()
        : null,
    };
    // Editing never sends status: the API changes it only via /status.
    if (!initial) input.status = values.status;

    setSubmitting(true);
    try {
      await onSubmit(input);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className="panel form" onSubmit={handleSubmit}>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <div className="form-grid">
        <label>
          Company *
          <input {...bind("company")} maxLength={120} required />
        </label>
        <label>
          Role *
          <input {...bind("role_title")} maxLength={120} required />
        </label>
        {!initial && (
          <label>
            Status
            <select
              value={values.status}
              onChange={(event) =>
                setValues((current) => ({
                  ...current,
                  status:
                    APPLICATION_STATUSES.find(
                      (value) => value === event.target.value,
                    ) ?? "applied",
                }))
              }
            >
              {APPLICATION_STATUSES.map((value) => (
                <option key={value} value={value}>
                  {STATUS_LABELS[value]}
                </option>
              ))}
            </select>
          </label>
        )}
        <label>
          Applied date *
          <input type="date" {...bind("applied_date")} required />
        </label>
        <label>
          Interview date and time
          <input type="datetime-local" {...bind("interview_date")} />
        </label>
        <label>
          Source
          <input
            {...bind("source")}
            maxLength={50}
            placeholder="LinkedIn, Bdjobs, referral…"
          />
        </label>
        <label>
          Location
          <input {...bind("location")} maxLength={100} />
        </label>
        <label>
          Salary min (BDT / month)
          <input type="number" min={0} step={1} {...bind("salary_min")} />
        </label>
        <label>
          Salary max (BDT / month)
          <input type="number" min={0} step={1} {...bind("salary_max")} />
        </label>
        <label className="full">
          Job post URL
          <input
            type="url"
            {...bind("job_url")}
            maxLength={500}
            placeholder="https://…"
          />
        </label>
      </div>
      <div className="form-actions">
        <button type="submit" disabled={submitting}>
          {submitting ? "Saving…" : submitLabel}
        </button>
        <Link to={cancelTo} className="button secondary">
          Cancel
        </Link>
      </div>
    </form>
  );
}