import { Link } from "react-router-dom";
import { getMonthly, getSummary, getUpcoming } from "../api/stats";
import { APPLICATION_STATUSES } from "../api/types";
import { StatusBadge } from "../components/StatusBadge";
import { EmptyState } from "../components/EmptyState";
import { ErrorMessage } from "../components/ErrorMessage";
import { useFetch } from "../hooks/useFetch";
import { formatDateTime } from "../lib/format";

const BAR_MAX_HEIGHT = 150; // px

function monthDate(month: string): Date {
  const [year, monthNumber] = month.split("-").map(Number);
  return new Date(year, monthNumber - 1, 1);
}

export function StatsPage() {
  const { data, error, loading, reload } = useFetch("stats", async () => {
    const [summary, monthly, upcoming] = await Promise.all([
      getSummary(),
      getMonthly(),
      getUpcoming(),
    ]);
    return { summary, monthly, upcoming };
  });

  if (loading && !data) return <p className="center-note">Loading…</p>;
    if (error || !data) {
    return <ErrorMessage message={error ?? "Could not load stats"} onRetry={reload} />;
  }
  const { summary, monthly, upcoming } = data;
  if (summary.total === 0) {
    return (
      <>
        <h1>Stats</h1>
        <EmptyState
          title="Nothing to chart yet"
          action={
            <Link to="/applications/new" className="button">
              Add an application
            </Link>
          }
        >
          Your stats appear after you add your first application.
        </EmptyState>
      </>
    );
  }
  const maxCount = Math.max(1, ...monthly.map((item) => item.count));

  return (
    <>
      <h1>Stats</h1>

      <div className="stat-cards">
        <div className="stat-card">
          <span className="stat-label">Total applications</span>
          <span className="stat-value">{summary.total}</span>
        </div>
        <div className="stat-card">
          <span className="stat-label">Response rate</span>
          <span className="stat-value">{summary.response_rate}%</span>
          <span className="hint">Reached interview, offer or rejection</span>
        </div>
        {APPLICATION_STATUSES.map((status) => (
          <div className="stat-card" key={status}>
            <StatusBadge status={status} />
            <span className="stat-value">{summary.by_status[status]}</span>
          </div>
        ))}
      </div>

      <section className="panel">
        <h2>Applications per month</h2>
        <div
          className="chart"
          role="img"
          aria-label="Bar chart of applications per month for the last 12 months"
        >
          {monthly.map((item) => {
            const date = monthDate(item.month);
            const title = `${date.toLocaleDateString(undefined, {
              month: "long",
              year: "numeric",
            })}: ${item.count}`;
            return (
              <div className="chart-col" key={item.month} title={title}>
                <span className="chart-count">{item.count || ""}</span>
                <div
                  className="chart-bar"
                  style={{
                    height: `${Math.round((item.count / maxCount) * BAR_MAX_HEIGHT)}px`,
                  }}
                />
                <span className="chart-label">
                  {date.toLocaleDateString(undefined, { month: "short" })}
                </span>
              </div>
            );
          })}
        </div>
      </section>

      <section className="panel">
        <h2>Upcoming interviews (next 14 days)</h2>
        {upcoming.length === 0 ? (
          <p className="muted">No interviews scheduled.</p>
        ) : (
          <ul className="upcoming">
            {upcoming.map((item) => (
              <li key={item.id}>
                <span>
                  <Link to={`/applications/${item.id}`} className="row-title">
                    {item.company}
                  </Link>{" "}
                  <span className="muted">{item.role_title}</span>
                </span>
                <span className="upcoming-meta">
                  <StatusBadge status={item.status} />
                  <time dateTime={item.interview_date}>
                    {formatDateTime(item.interview_date)}
                  </time>
                </span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </>
  );
}