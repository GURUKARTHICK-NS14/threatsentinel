import { useEffect, useState } from "react";

export default function Hunting() {
  const [hunts, setHunts] = useState([]);
  const [status, setStatus] = useState("Loading…");

  useEffect(() => {
    fetch("/api/hunting")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((d) => { setHunts(d.hunts); setStatus(""); })
      .catch((e) => setStatus(`Could not load: ${e.message}`));
  }, []);

  return (
    <main className="min-h-screen bg-slate-950 p-6 text-slate-100">
      <h1 className="text-2xl font-bold">Threat Hunting</h1>
      <p className="text-sm text-amber-400">Drafts, not tested on real logs. A match needs investigation.</p>
      <p className="my-3 text-sm">{status || `${hunts.length} hunts`}</p>
      {hunts.map((h) => (
        <section key={h.url} className="mb-4 rounded border border-slate-800 bg-slate-900 p-4 text-sm">
          <a className="text-sky-400 underline" href={h.url} target="_blank" rel="noreferrer">{h.title}</a>
          <p className="my-2">{h.hypothesis}</p>
          {["sentinel", "splunk", "sigma"].map((k) => (
            <details key={k} className="mt-2">
              <summary className="cursor-pointer uppercase">{k}</summary>
              <pre className="overflow-x-auto bg-slate-950 p-3">{h[k]}</pre>
            </details>
          ))}
        </section>
      ))}
    </main>
  );
}
