import results from "../eval-results.json";
import { useTitle } from "../lib";

type Run = (typeof results.runs)[number];
const LABELS: Record<string, string> = {
  rules: "Rules (this demo)",
  claude: "Claude",
  "ollama:llama3.1:8b": "Llama 3.1 8B, local",
  "ollama:qwen3-vl:4b-instruct": "Qwen3-VL 4B, local",
};
const label = (run: Run) => LABELS[run.name] ?? run.name;
const percent = (value: number) => `${Math.round(value * 100)}%`;
const time = (ms: number) => (ms < 10 ? "under 10 ms" : ms < 1000 ? `${Math.round(ms)} ms` : `${(ms / 1000).toFixed(1)} s`);

function Scores({ split, caption }: { split: "holdout" | "dev"; caption: string }) {
  const runs = [...results.runs].sort((a, b) => b[split].f1 - a[split].f1);
  return (
    <div className="table-scroll" tabIndex={0} role="group" aria-label={caption}>
      <table>
        <caption>{caption}</caption>
        <thead>
          <tr>
            <th scope="col">Analyzer</th><th scope="col">Skills, F1</th><th scope="col">Precision</th>
            <th scope="col">Recall</th><th scope="col">Level correct</th><th scope="col">Median time</th>
          </tr>
        </thead>
        <tbody>
          {runs.map((run) => (
            <tr key={run.name}>
              <th scope="row">{label(run)}</th>
              <td><span className="bar" style={{ inlineSize: `${run[split].f1 * 4}rem` }} aria-hidden="true" />{percent(run[split].f1)}</td>
              <td>{percent(run[split].precision)}</td><td>{percent(run[split].recall)}</td>
              <td>{percent(run[split].level_accuracy)}</td><td>{time(run.median_ms)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default function Quality() {
  useTitle("Quality");
  const rules = results.runs.find((r) => r.name === "rules")!;
  return (
    <div className="prose">
      <div className="intro">
        <h1>How often the analysis is right</h1>
        <p>
          On resumes written together with the rules, the rules score {percent(rules.dev.f1)}. On new ones they drop
          to {percent(rules.holdout.f1)}. Only the second number says something about real use.
        </p>
      </div>
      <h2>New resumes</h2>
      <Scores split="holdout" caption={`${rules.holdout.resumes} resumes written after the rules were finished`} />
      <h2>Familiar resumes</h2>
      <Scores split="dev" caption={`${rules.dev.resumes} resumes used while writing the rules`} />
      <h2>Where the rules fail</h2>
      <ul>
        {rules.errors.filter((e) => e.split === "holdout").map((e) => (
          <li key={e.id}>
            <code>{e.id}</code>:{" "}
            {[
              e.missed.length && `missed ${e.missed.join(", ")}`,
              e.extra.length && `added ${e.extra.join(", ")} by mistake`,
              e.level !== e.expected_level && `level ${e.level} instead of ${e.expected_level}`,
            ].filter(Boolean).join("; ")}
          </li>
        ))}
      </ul>
      <h2>What these numbers do not show</h2>
      <ul>
        <li>The set is small, so a difference of a few percent between analyzers means nothing.</li>
        <li>All resumes are fictional, short and in English, and were labelled without a second reviewer.</li>
        <li>Time was measured on one laptop. It compares the analyzers, not servers.</li>
      </ul>
      <p>
        F1 combines precision (how many found skills are correct) and recall (how many real skills were found).
      </p>
    </div>
  );
}
