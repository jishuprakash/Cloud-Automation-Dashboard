import { useCallback, useEffect, useState } from "react";
import { api } from "./api";
import "./App.css";

function StatusBadge({ status }) {
  const normalized = (status || "unknown").toLowerCase();
  const variant =
    normalized === "success" || normalized === "active" || normalized === "healthy"
      ? "success"
      : normalized === "pending"
        ? "warning"
        : normalized === "failed"
          ? "danger"
          : "default";
  return <span className={`badge badge-${variant}`}>{status}</span>;
}

export default function App() {
  const [health, setHealth] = useState(null);
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [provisioning, setProvisioning] = useState(false);
  const [error, setError] = useState(null);
  const [stackName, setStackName] = useState("demo-stack");

  const loadData = useCallback(async () => {
    setError(null);
    try {
      const [healthData, statusData] = await Promise.all([
        api.getHealth(),
        api.getStatus(),
      ]);
      setHealth(healthData);
      setStatus(statusData);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 30000);
    return () => clearInterval(interval);
  }, [loadData]);

  const handleProvision = async () => {
    setProvisioning(true);
    setError(null);
    try {
      await api.provisionStack({
        stack_name: stackName,
        region: "us-east-1",
        environment: "production",
        triggered_by: "dashboard",
      });
      await loadData();
    } catch (err) {
      setError(err.message);
    } finally {
      setProvisioning(false);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <div className="header-inner">
          <div className="logo">
            <span className="logo-icon">☁</span>
            <div>
              <h1>Cloud Automation Platform</h1>
              <p>Infrastructure automation & deployment orchestration</p>
            </div>
          </div>
          {health && (
            <div className="health-pill">
              <span className="pulse" />
              {health.status} · {health.uptime_seconds}s uptime
            </div>
          )}
        </div>
      </header>

      <main className="main">
        {error && <div className="alert alert-error">{error}</div>}

        <section className="card provision-card">
          <h2>Provision Stack</h2>
          <p className="muted">Automate AWS resource provisioning via REST API</p>
          <div className="provision-form">
            <input
              type="text"
              value={stackName}
              onChange={(e) => setStackName(e.target.value)}
              placeholder="Stack name"
              className="input"
            />
            <button
              type="button"
              className="btn btn-primary"
              onClick={handleProvision}
              disabled={provisioning}
            >
              {provisioning ? "Provisioning…" : "Provision Stack"}
            </button>
          </div>
        </section>

        {loading ? (
          <p className="loading">Loading dashboard…</p>
        ) : (
          <div className="grid">
            <section className="card">
              <h2>Recent Deployments</h2>
              <p className="count">{status?.deployment_count ?? 0} tracked</p>
              <ul className="list">
                {(status?.recent_deployments ?? []).map((d) => (
                  <li key={d.id} className="list-item">
                    <div>
                      <strong>{d.name}</strong>
                      <span className="muted"> · {d.environment}</span>
                    </div>
                    <StatusBadge status={d.status} />
                  </li>
                ))}
                {!status?.recent_deployments?.length && (
                  <li className="muted">No deployments yet</li>
                )}
              </ul>
            </section>

            <section className="card">
              <h2>Infrastructure Resources</h2>
              <p className="count">{status?.resource_count ?? 0} resources</p>
              <ul className="list">
                {(status?.recent_resources ?? []).map((r) => (
                  <li key={r.id} className="list-item">
                    <div>
                      <strong>{r.name}</strong>
                      <span className="mono muted"> {r.resource_type}</span>
                      {r.region && <span className="muted"> · {r.region}</span>}
                    </div>
                    <StatusBadge status={r.status} />
                  </li>
                ))}
                {!status?.recent_resources?.length && (
                  <li className="muted">No resources yet — provision a stack</li>
                )}
              </ul>
            </section>
          </div>
        )}

        <section className="card endpoints-card">
          <h2>API Endpoints</h2>
          <table className="table">
            <thead>
              <tr>
                <th>Method</th>
                <th>Path</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><code>GET</code></td>
                <td><code>/health</code></td>
                <td>Liveness probe</td>
              </tr>
              <tr>
                <td><code>GET</code></td>
                <td><code>/ready</code></td>
                <td>Readiness probe</td>
              </tr>
              <tr>
                <td><code>GET</code></td>
                <td><code>/metrics</code></td>
                <td>Prometheus metrics</td>
              </tr>
              <tr>
                <td><code>GET</code></td>
                <td><code>/api/v1/automation/status</code></td>
                <td>Dashboard summary</td>
              </tr>
              <tr>
                <td><code>POST</code></td>
                <td><code>/api/v1/automation/provision</code></td>
                <td>Provision infrastructure stack</td>
              </tr>
            </tbody>
          </table>
        </section>
      </main>

      <footer className="footer">
        Flask · Docker · Nginx · GitHub Actions · AWS EC2
      </footer>
    </div>
  );
}
