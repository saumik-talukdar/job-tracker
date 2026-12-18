import { useNavigate, useParams } from "react-router-dom";
import { updateApplication } from "../api/applications";
import { ApplicationForm } from "../components/ApplicationForm";
import { ErrorMessage } from "../components/ErrorMessage";
import { useApplication } from "../hooks/useApplication";
import { parseId } from "../lib/params";

export function EditApplicationPage() {
  const applicationId = parseId(useParams().id);
  const navigate = useNavigate();
  const { data, error, loading } = useApplication(applicationId);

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

  return (
    <>
      <h1>Edit application</h1>
      <ApplicationForm
        key={application.id}
        initial={application}
        submitLabel="Save changes"
        cancelTo={`/applications/${application.id}`}
        onSubmit={async (input) => {
          await updateApplication(application.id, input);
          navigate(`/applications/${application.id}`);
        }}
      />
    </>
  );
}