import { getApplication } from "../api/applications";
import { ApiError } from "../api/client";
import { useFetch } from "./useFetch";

export function useApplication(applicationId: number | null) {
  return useFetch(`application-${applicationId}`, () =>
    applicationId === null
      ? Promise.reject(new ApiError(404, "Application not found"))
      : getApplication(applicationId),
  );
}