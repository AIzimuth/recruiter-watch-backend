import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "./App";
import { highlight, readFilters } from "./lib";

const companies = [
  { id: 1, name: "Alpha", industry: "Fintech", tech_stack: "Java, Spring", avg_rating: 4.5, review_count: 2 },
  { id: 2, name: "Beta", industry: "Health", tech_stack: "JavaScript", avg_rating: 2, review_count: 1 },
];
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const fetchMock = vi.fn();
const open = (path: string) => render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);

beforeEach(() => {
  window.scrollTo = vi.fn();
  fetchMock.mockReset().mockImplementation(async () => json(companies));
  vi.stubGlobal("fetch", fetchMock);
});
afterEach(cleanup);

test("highlight handles characters outside the basic plane", () => {
  expect(highlight("🙂 Go!", [{ skill: "Go", start: 2, end: 4 }])).toEqual([{ text: "🙂 " }, { text: "Go", skill: "Go" }, { text: "!" }]);
});

test("invalid rating in the address is ignored", () => {
  expect(readFilters(new URLSearchParams("rating=abc&q=x"))).toEqual({ q: "x", skill: "", rating: 0 });
});

test("filters are read from the address and can be cleared", async () => {
  open("/companies?skill=Java&rating=4");
  expect(await screen.findByText("1 of 2 companies")).toBeTruthy();
  expect(screen.queryByText("Beta")).toBeNull();
  await userEvent.type(screen.getByLabelText("Name or industry"), "zzz");
  await userEvent.click(screen.getByRole("button", { name: "Clear filters" }));
  expect(screen.getByText("2 of 2 companies")).toBeTruthy();
});

test("a failed load can be retried", async () => {
  fetchMock.mockImplementationOnce(async () => json({}, 500));
  open("/companies");
  await userEvent.click(await screen.findByRole("button", { name: "Try again" }));
  expect(await screen.findByText("2 of 2 companies")).toBeTruthy();
});

test("short resume is rejected without a request and focus returns to the field", async () => {
  open("/");
  await userEvent.click(screen.getByRole("button", { name: "Find matches" }));
  expect(screen.getByRole("alert").textContent).toContain("at least 20");
  expect(document.activeElement).toBe(screen.getByLabelText("Or paste resume text"));
  expect(fetchMock).not.toHaveBeenCalled();
});

test("resume text survives a server error, then the result is shown", async () => {
  fetchMock
    .mockImplementationOnce(async () => json({}, 500))
    .mockImplementationOnce(async () => json({
      level: "Senior", skills: ["Java"], mentions: [],
      matched_companies: [{ ...companies[0], skill_match: 1, matched_skills: ["Java"] }],
    }));
  open("/");
  await userEvent.click(screen.getByRole("button", { name: "Backend" }));
  expect((await screen.findByText(/Your text is still here/))).toBeTruthy();
  expect((screen.getByLabelText("Or paste resume text") as HTMLTextAreaElement).value).toContain("Payment services");
  await userEvent.click(screen.getByRole("button", { name: "Find matches" }));
  expect(await screen.findByText("Senior level, 1 skill found")).toBeTruthy();
  expect(screen.getByRole("link", { name: "Alpha" }).getAttribute("href")).toBe("/companies/1");
});
