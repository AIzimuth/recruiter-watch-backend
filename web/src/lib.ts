import { useEffect, useState } from "react";
import type { Company, Mention } from "./api";

export const splitStack = (stack: string | null) => (stack ?? "").split(",").map((s) => s.trim()).filter(Boolean);

/** Cuts the text into plain and highlighted parts. The API counts Unicode code points, JS strings count UTF-16 units. */
export function highlight(text: string, mentions: Mention[]): { text: string; skill?: string }[] {
  const chars = Array.from(text);
  const parts: { text: string; skill?: string }[] = [];
  let position = 0;
  for (const { skill, start, end } of mentions) {
    if (start > position) parts.push({ text: chars.slice(position, start).join("") });
    parts.push({ text: chars.slice(start, end).join(""), skill });
    position = end;
  }
  if (position < chars.length) parts.push({ text: chars.slice(position).join("") });
  return parts;
}

export type Filters = { q: string; skill: string; rating: number };

export function readFilters(params: URLSearchParams): Filters {
  const rating = Number(params.get("rating"));
  return { q: params.get("q") ?? "", skill: params.get("skill") ?? "", rating: [3, 4].includes(rating) ? rating : 0 };
}

export function filterCompanies(companies: Company[], { q, skill, rating }: Filters): Company[] {
  const query = q.trim().toLowerCase();
  return companies.filter(
    (c) =>
      `${c.name} ${c.industry}`.toLowerCase().includes(query) &&
      (!skill || splitStack(c.tech_stack).includes(skill)) &&
      c.avg_rating >= rating,
  );
}

export function useTitle(title: string) {
  useEffect(() => {
    document.title = `${title} | RecruiterWatch`;
  }, [title]);
}

type Loadable<T> = { status: "loading" } | { status: "error"; retry: () => void } | { status: "ready"; data: T };

/** `load` must be stable between renders. */
export function useLoad<T>(load: (signal: AbortSignal) => Promise<T>): Loadable<T> {
  const [attempt, setAttempt] = useState(0);
  const [state, setState] = useState<Loadable<T>>({ status: "loading" });
  useEffect(() => {
    const controller = new AbortController();
    setState({ status: "loading" });
    load(controller.signal).then(
      (data) => !controller.signal.aborted && setState({ status: "ready", data }),
      () => !controller.signal.aborted && setState({ status: "error", retry: () => setAttempt((n) => n + 1) }),
    );
    return () => controller.abort();
  }, [load, attempt]);
  return state;
}
