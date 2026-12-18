import { useNavigate } from "react-router-dom";
import { createApplication } from "../api/applications";
import { ApplicationForm } from "../components/ApplicationForm";

export function NewApplicationPage() {
  const navigate = useNavigate();

  return (
    <>
      <h1>Add application</h1>
      <ApplicationForm
        submitLabel="Add application"
        cancelTo="/applications"
        onSubmit={async (input) => {
          const created = await createApplication(input);
          navigate(`/applications/${created.id}`);
        }}
      />
    </>
  );
}