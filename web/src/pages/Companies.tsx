import { useSearchParams } from "react-router";
import { getCompanies } from "../api";
import { filterCompanies, readFilters, splitStack, useLoad, useTitle } from "../lib";
import { CompanyRow, LoadError } from "../parts";

export default function Companies() {
  useTitle("Companies");
  const companies = useLoad(getCompanies);
  const [params, setParams] = useSearchParams();
  const filters = readFilters(params);

  function update(name: string, value: string) {
    setParams((previous) => {
      const next = new URLSearchParams(previous);
      if (value) next.set(name, value);
      else next.delete(name);
      return next;
    }, { replace: true, preventScrollReset: true });
  }

  const all = companies.status === "ready" ? companies.data : [];
  const skills = [...new Set(all.flatMap((c) => splitStack(c.tech_stack)))].sort((a, b) => a.localeCompare(b));
  const found = filterCompanies(all, filters);

  return (
    <>
      <div className="intro">
        <h1>Companies</h1>
        <p>Fictional companies and reviews. Filters are kept in the address, so a search can be shared as a link.</p>
      </div>
      <search>
        <form className="filters" onSubmit={(e) => e.preventDefault()}>
          <div>
            <label htmlFor="q">Name or industry</label>
            <input id="q" name="q" type="search" value={filters.q} autoCorrect="off" autoCapitalize="none" spellCheck={false} onChange={(e) => update("q", e.target.value)} />
          </div>
          <div>
            <label htmlFor="skill">Skill</label>
            <select id="skill" name="skill" value={filters.skill} onChange={(e) => update("skill", e.target.value)}>
              <option value="">Any</option>
              {filters.skill && !skills.includes(filters.skill) && <option>{filters.skill}</option>}
              {skills.map((s) => <option key={s}>{s}</option>)}
            </select>
          </div>
          <div>
            <label htmlFor="rating">Rating</label>
            <select id="rating" name="rating" value={filters.rating || ""} onChange={(e) => update("rating", e.target.value)}>
              <option value="">Any</option>
              <option value="3">3 and up</option>
              <option value="4">4 and up</option>
            </select>
          </div>
        </form>
      </search>
      {companies.status === "error" && <LoadError retry={companies.retry} />}
      <p role="status" className="muted count">
        {companies.status === "loading" ? "Loading companies…" : companies.status === "ready" ? `${found.length} of ${all.length} companies` : ""}
      </p>
      {companies.status === "ready" && (found.length ? (
        <>
          <h2 className="visually-hidden">Results</h2>
          <ul className="companies wide" role="list">{found.map((c) => <CompanyRow key={c.id} company={c} matched={undefined} />)}</ul>
        </>
      ) : (
        <div className="notice">
          <p>No company fits these filters.</p>
          <button type="button" onClick={() => setParams({}, { replace: true })}>Clear filters</button>
        </div>
      ))}
    </>
  );
}
