import { useEffect, useState } from "react";

function Badge({ label, status }) {
  const color = status === "VERIFIED" ? (label === "Exploitation" ? "bg-red-700" : "bg-emerald-700") : "bg-slate-600";
  return <span className={`rounded px-2 py-1 text-xs ${color}`}>{label}: {status ?? "NOT CHECKED"}</span>;
}

export default function App() {
  const [threats, setThreats] = useState(null);
  const [error, setError] = useState("");

  const [search, setSearch] = useState("");
  const [exploitedOnly, setExploitedOnly] = useState(false);
  const [publishedOnly, setPublishedOnly] = useState(true);
  const isExploited = (t) => t.claims.exploited?.status === "VERIFIED";
  const shown = threats?.filter((t) =>
    (!exploitedOnly || isExploited(t)) &&
    (!publishedOnly || t.publication.published) &&
    (t.cve_id + " " + t.articles.map((a) => a.title).join(" "))
      .toLowerCase().includes(search.toLowerCase()));

  useEffect(() => {
    fetch("/api/threats")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((data) => setThreats(data.threats))
      .catch((e) => setError(e.message));
  }, []);

  return (
    <main className="min-h-screen bg-slate-950 p-6 text-slate-100">
      <h1 className="text-2xl font-bold">ThreatSentinel AI</h1>
      {error && <p className="mt-4 text-red-400">Could not load: {error}</p>}
      {!error && !threats && <p className="mt-4">Loading…</p>}
      {threats?.length === 0 && <p className="mt-4">No linked CVEs yet.</p>}
      {threats && (
        <div className="mt-4 flex flex-wrap items-center gap-4 text-sm">
          <span>Linked CVEs: {threats.length}</span>
          <span className="text-red-400">Actively exploited: {threats.filter(isExploited).length}</span>
          <input className="rounded border border-slate-700 bg-slate-900 px-3 py-1"
            placeholder="Search CVE or title" value={search}
            onChange={(e) => setSearch(e.target.value)} />
          <label className="flex gap-2">
            <input type="checkbox" checked={publishedOnly}
              onChange={(e) => setPublishedOnly(e.target.checked)} />
            Published only
          </label>
          <label className="flex gap-2">
            <input type="checkbox" checked={exploitedOnly}
              onChange={(e) => setExploitedOnly(e.target.checked)} />
            Exploited only
          </label>
        </div>
      )}
      <div className="mt-6 grid gap-4">
        {shown?.map((t) => (
          <section key={t.cve_id} className="rounded-lg border border-slate-800 bg-slate-900 p-4">
            <h2 className="font-semibold">{t.cve_id}</h2>
            <div className="mt-2 flex flex-wrap gap-2">
              <Badge label="CVE exists" status={t.claims.exists?.status} />
              <Badge label="Exploitation" status={t.claims.exploited?.status} />
            </div>
            {!t.publication.published && (
              <p className="mt-2 text-sm text-amber-400">Held: {t.publication.held_reasons.join(", ")}</p>
            )}
            <ul className="mt-3 space-y-2 text-sm">
              {t.articles.map((a) => (
                <li key={a.url}>
                  <a className="text-sky-400 underline" href={a.url} target="_blank" rel="noreferrer">{a.title}</a>
                  <p className="text-slate-400">…{a.evidence}…</p>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </main>
  );
}
