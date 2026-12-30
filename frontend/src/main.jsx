import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import IocExplorer from "./IocExplorer.jsx";
import MitreExplorer from "./MitreExplorer.jsx";
import Hunting from "./Hunting.jsx";
import "./index.css";

function Root() {
  const [hash, setHash] = useState(location.hash);
  useEffect(() => {
    const change = () => setHash(location.hash);
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);
  return (
    <>
      <nav className="flex gap-4 bg-slate-900 px-6 py-3 text-sky-400">
        <a href="#threats">Threats</a>
        <a href="#iocs">IOC Explorer</a><a href="#hunting">Hunting</a><a href="#mitre">MITRE ATT&CK</a>
      </nav>
      {hash === "#hunting" ? <Hunting /> : hash === "#iocs" ? <IocExplorer /> : hash === "#mitre" ? <MitreExplorer /> : <App />}
    </>
  );
}

createRoot(document.getElementById("root")).render(<Root />);


