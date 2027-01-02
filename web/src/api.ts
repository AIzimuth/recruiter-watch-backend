export type Company = {
  id: number;
  name: string;
  industry: string;
  tech_stack: string | null;
  avg_rating: number;
  review_count: number;
};
export type Match = Company & { skill_match: number; matched_skills: string[] };
export type Review = { id: number; rating: number; comment: string | null };
export type Mention = { skill: string; start: number; end: number };
export type Preview = { level: string; skills: string[]; mentions: Mention[]; matched_companies: Match[] };

export class ApiError extends Error {
  constructor(readonly status: number) {
    super(`Request failed with status ${status}`);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, init);
  if (!response.ok) throw new ApiError(response.status);
  return response.json() as Promise<T>;
}

export const getCompanies = (signal: AbortSignal) => request<Company[]>("/companies/", { signal });
export const getReviews = (id: number, signal: AbortSignal) => request<Review[]>(`/companies/${id}/reviews/`, { signal });
export const previewResume = (text: string) =>
  request<Preview>("/resume/preview", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
