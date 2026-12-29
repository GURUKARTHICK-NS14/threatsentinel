import { useEffect, useState } from "react";

export default function IocExplorer() {
  const [rows, setRows] = useState([]);
  const [status, setStatus] = useState("Loading…");
  const [search, setSearch] = useState("");

  useEffect(() => {
    fetch("/api/iocs")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((d) => { setRows(d.iocs); setStatus(""); })
      .catch((e) => setStatus(`Could not load: ${e.message}`));
  }, []);

  const shown = rows.filter((i) =>
    (i.value + " " + i.type + " " + i.title).toLowerCase().includes(search.toLowerCase()));

  return (
    <main className="min-h-screen bg-slate-950 p-6 text-slate-100">
      <h1 className="text-2xl font-bold">IOC Explorer</h1>
      <p className="text-sm text-slate-400">Reported by the source, not independently verified.</p>
      <input className="my-4 rounded border border-slate-700 bg-slate-900 px-3 py-1"
        placeholder="Search IP, type or title" value={search}
        onChange={(e) => setSearch(e.target.value)} />
      <p className="mb-3 text-sm">{status || `${shown.length} results`}</p>
      {shown.map((i, n) => (
        <div key={n} className="mb-2 rounded border border-slate-800 bg-slate-900 p-3 text-sm">
          <code className="text-amber-300">{i.value}</code> <span className="text-slate-500">{i.type}</span>
          <a className="ml-3 text-sky-400 underline" href={i.url} target="_blank" rel="noreferrer">{i.title}</a>
          <p className="text-slate-400">…{i.evidence}…</p>
        </div>
      ))}
    </main>
  );
}
