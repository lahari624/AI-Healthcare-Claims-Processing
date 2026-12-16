import axios from "axios";

export const api = axios.create({
  baseURL: "/api/v1",
});

export function apiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) return detail.map((d: any) => d.msg).join(", ");
    return error.message || "Something went wrong. Please try again.";
  }
  return "An unexpected error occurred";
}
