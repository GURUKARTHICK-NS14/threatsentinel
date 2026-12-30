import { useEffect, useState } from "react";

export default function MitreExplorer() {
  const [rows, setRows] = useState([]);
  const [status, setStatus] = useState("Loading…");

  useEffect(() => {
    fetch("/api/techniques")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((d) => { setRows(d.techniques); setStatus(""); })
      .catch((e) => setStatus(`Could not load: ${e.message}`));
  }, []);

  return (
    <main className="min-h-screen bg-slate-950 p-6 text-slate-100">
      <h1 className="text-2xl font-bold">MITRE ATT&CK Explorer</h1>
      <p className="text-sm text-slate-400">Technique IDs written in the source articles.</p>
      <p className="my-3 text-sm">{status || `${rows.length} mappings`}</p>
      {rows.map((t, n) => (
        <div key={n} className="mb-2 rounded border border-slate-800 bg-slate-900 p-3 text-sm">
          <a className="font-mono text-amber-300" target="_blank" rel="noreferrer"
            href={`https://attack.mitre.org/techniques/${t.id.replace(".", "/")}/`}>{t.id}</a>
          <span className="ml-2 font-semibold">{t.name}</span>
          <span className="ml-2 text-slate-500">{t.tactics}</span>
          <a className="ml-3 text-sky-400 underline" href={t.url} target="_blank" rel="noreferrer">{t.title}</a>
          <p className="text-slate-400">…{t.evidence}…</p>
        </div>
      ))}
    </main>
  );
}
