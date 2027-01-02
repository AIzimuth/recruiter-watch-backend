import { type FormEvent, useRef, useState } from "react";
import { Link } from "react-router";
import { ApiError, type Preview, previewResume } from "../api";
import { highlight, useTitle } from "../lib";
import { CompanyRow } from "../parts";

const SAMPLES = [
  { name: "Frontend", text: "Frontend developer, 4 years of experience.\n\nBuilt a booking product in React and TypeScript, later moved it to NextJS. Data comes over GraphQL, layouts from Figma.\n\nI have not worked with Kubernetes: a separate team handled deployment." },
  { name: "Backend", text: "Senior backend engineer, 8 years.\n\nPayment services in Java and Spring, PostgreSQL for storage, events through Kafka. Everything ships in Docker.\n\nWrote a few internal pages in JavaScript." },
  { name: "Infrastructure", text: "DevOps engineer, 6 years.\n\nAWS described in Terraform, clusters on K8s, small services in Golang with gRPC.\n\nI go on call once a month and mentor two engineers." },
];
const MIN = 20;

export default function Match() {
  useTitle("Match a resume");
  const [text, setText] = useState("");
  const [result, setResult] = useState<{ text: string; data: Preview } | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const field = useRef<HTMLTextAreaElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);

  function change(value: string) {
    setText(value);
    setError("");
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    void analyze(text);
  }

  async function analyze(text: string) {
    if (busy) return;
    if (text.trim().length < MIN) {
      setError(`Paste at least ${MIN} characters of the resume.`);
      field.current?.focus();
      return;
    }
    setBusy(true);
    try {
      const data = await previewResume(text);
      setResult({ text, data });
      requestAnimationFrame(() => heading.current?.focus());
    } catch (reason) {
      setError(
        reason instanceof ApiError && reason.status === 422
          ? "The resume must be between 20 and 20,000 characters."
          : "Could not analyze the resume. Your text is still here, try again.",
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <div className="intro">
        <h1>Find companies that use what you know</h1>
        <p>Paste a resume. The skills found in it are marked right in the text, so you can check every match.</p>
      </div>
      <div className="split">
        <form onSubmit={submit} noValidate>
          <fieldset>
            <legend>Try an example</legend>
            {SAMPLES.map((sample) => (
              <button key={sample.name} type="button" onClick={() => { change(sample.text); void analyze(sample.text); }}>{sample.name}</button>
            ))}
          </fieldset>
          <label htmlFor="resume">Or paste resume text</label>
          <p id="resume-hint" className="muted">The text is analyzed on the server and is not stored.</p>
          <textarea
            id="resume" name="resume" ref={field} value={text} maxLength={20000} required
            aria-describedby={error ? "resume-hint resume-error" : "resume-hint"} aria-invalid={error ? true : undefined}
            onChange={(e) => change(e.target.value)}
          />
          <p id="resume-error" className="error" role="alert">{error}</p>
          <div className="actions">
            <button type="submit" className="primary" disabled={busy}>{busy ? "Analyzing…" : "Find matches"}</button>
          </div>
        </form>

        <div className="result" aria-busy={busy}>
          {result ? (
            <>
              <h2 ref={heading} tabIndex={-1}>
                {result.data.skills.length
                  ? `${result.data.level} level, ${result.data.skills.length} ${result.data.skills.length === 1 ? "skill" : "skills"} found`
                  : "No known skills found"}
              </h2>
              <p className="evidence">
                {highlight(result.text, result.data.mentions).map((part, i) =>
                  part.skill ? <mark key={i}>{part.text}</mark> : part.text,
                )}
              </p>
              {result.data.matched_companies.length ? (
                <>
                  <h2>Matching companies</h2>
                  <ol className="companies" role="list">
                    {result.data.matched_companies.map((c) => <CompanyRow key={c.id} company={c} matched={c.matched_skills} />)}
                  </ol>
                </>
              ) : (
                <p>No company in the demo uses these skills. <Link to="/companies">See all companies</Link></p>
              )}
              <p className="muted">
                This demo uses simple rules, not AI, and they make mistakes. <Link to="/quality">See how often</Link>
              </p>
            </>
          ) : (
            <p className="empty">Your resume will appear here with its <mark>skills</mark> marked, followed by the companies that match.</p>
          )}
        </div>
      </div>
    </>
  );
}
