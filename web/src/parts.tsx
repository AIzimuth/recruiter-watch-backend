import { Link } from "react-router";
import type { Company } from "./api";
import { splitStack } from "./lib";

export function Rating({ company }: { company: Company }) {
  if (!company.review_count) return <span className="muted">No reviews</span>;
  return (
    <span className="rating">
      <strong>{company.avg_rating.toFixed(1)}</strong>
      <span className="muted"> of 5, {company.review_count} {company.review_count === 1 ? "review" : "reviews"}</span>
    </span>
  );
}

export function CompanyRow({ company, matched }: { company: Company; matched?: string[] }) {
  const stack = splitStack(company.tech_stack);
  return (
    <li className="company">
      <div className="company-head">
        <h3><Link to={`/companies/${company.id}`}>{company.name}</Link></h3>
        <Rating company={company} />
      </div>
      <p className="muted">
        {company.industry}
        {matched && <>. Matches {matched.length} of {stack.length} skills</>}
      </p>
      <Stack stack={stack} matched={matched} />
    </li>
  );
}

export function Stack({ stack, matched = [] }: { stack: string[]; matched?: string[] }) {
  return (
    <ul className="stack" role="list">
      {stack.map((skill) => {
        const hit = matched.some((m) => m.toLowerCase() === skill.toLowerCase());
        return (
          <li key={skill}>
            {hit ? <mark><span className="visually-hidden">Matched: </span>{skill}</mark> : skill}
          </li>
        );
      })}
    </ul>
  );
}

export function LoadError({ retry }: { retry: () => void }) {
  return (
    <div role="alert" className="notice">
      <p>Could not load the data. Check your connection and try again.</p>
      <button type="button" onClick={retry}>Try again</button>
    </div>
  );
}
