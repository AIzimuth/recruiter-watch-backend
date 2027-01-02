import { useCallback } from "react";
import { Link, useParams } from "react-router";
import { getCompanies, getReviews } from "../api";
import { splitStack, useLoad, useTitle } from "../lib";
import { LoadError, Rating, Stack } from "../parts";

export default function CompanyPage() {
  const id = Number(useParams().id);
  const load = useCallback(async (signal: AbortSignal) => {
    const company = (await getCompanies(signal)).find((c) => c.id === id);
    return company ? { company, reviews: await getReviews(id, signal) } : null;
  }, [id]);
  const state = useLoad(load);
  const company = state.status === "ready" ? state.data?.company : undefined;
  useTitle(company?.name ?? "Company");

  if (state.status === "error") return <><h1>Company</h1><LoadError retry={state.retry} /></>;
  if (state.status === "loading") return <p role="status" className="muted loading">Loading company…</p>;
  if (!state.data || !company) return <><h1>Company not found</h1><p><Link to="/companies">See all companies</Link></p></>;

  return (
    <article className="detail">
      <p><Link to="/companies">All companies</Link></p>
      <h1>{company.name}</h1>
      <p className="muted">{company.industry}</p>
      <p><Rating company={company} /></p>
      <Stack stack={splitStack(company.tech_stack)} />
      <h2>Interview reviews</h2>
      {state.data.reviews.length ? (
        <ul className="reviews" role="list">
          {state.data.reviews.map((r) => (
            <li key={r.id}><strong>{r.rating} of 5</strong><p>{r.comment ?? "No comment"}</p></li>
          ))}
        </ul>
      ) : <p>No reviews yet.</p>}
    </article>
  );
}
