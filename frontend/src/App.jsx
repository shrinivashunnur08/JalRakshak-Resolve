import { useCallback, useEffect, useMemo, useState } from "react";

import {
  Activity,
  ArrowRight,
  CheckCircle2,
  ClipboardList,
  Database,
  FileClock,
  Layers3,
  MapPin,
  Plus,
  Search,
  ShieldCheck,
  Waves,
  Mic,
  ScanLine,
  BookOpen,
  CalendarClock,
  ShieldAlert,
  X,
} from "lucide-react";

import { api } from "./lib/api";
import CasePage from "./components/CasePage.jsx";
import EvidencePage from "./components/EvidencePage.jsx";
import MonitoringPage from "./components/MonitoringPage.jsx";
import VoicePage from "./components/VoicePage.jsx";
import FieldToolsPage from "./components/FieldToolsPage.jsx";
import AuditPage from "./components/AuditPage.jsx";
import MaintenancePage from "./components/MaintenancePage.jsx";

function formatDate(value) {
  if (!value) return "—";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "—";
  }

  return new Intl.DateTimeFormat("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  }).format(date);
}

function shortId(id) {
  return id ? id.slice(0, 12) : "—";
}

function Status({ status }) {
  return (
    <span className="status-pill">
      <span className="status-dot" />
      {status}
    </span>
  );
}

function NewReportModal({ assets, busy, error, onClose, onCreate }) {
  const [assetId, setAssetId] = useState(assets[0]?.id || "");

  const [description, setDescription] = useState("");

  function submit(event) {
    event.preventDefault();

    onCreate({
      asset_id: assetId,
      description: description.trim(),
    });
  }

  return (
    <div className="modal-overlay">
      <div
        className="report-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="report-title"
      >
        <div className="modal-heading">
          <div>
            <p className="eyebrow">NEW FIELD RECORD / 001</p>

            <h2 id="report-title">Record an incident.</h2>
          </div>

          <button
            className="icon-button"
            type="button"
            aria-label="Close report form"
            onClick={onClose}
            disabled={busy}
          >
            <X size={19} />
          </button>
        </div>

        <p className="modal-description">
          Describe what the operator observed. This records a report; it does
          not diagnose a fault or reserve equipment.
        </p>

        <form onSubmit={submit}>
          <label htmlFor="asset">Equipment</label>

          <select
            id="asset"
            value={assetId}
            onChange={(event) => setAssetId(event.target.value)}
            required
          >
            {assets.map((asset) => (
              <option key={asset.id} value={asset.id}>
                {asset.id} — {asset.site}
              </option>
            ))}
          </select>

          <label htmlFor="description">Operator observation</label>

          <textarea
            id="description"
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            minLength={10}
            maxLength={800}
            required
            rows={5}
            placeholder={
              "Example: Pump P-02 has high vibration " +
              "and repeatedly trips during operation."
            }
          />

          <p className="field-hint">
            Minimum 10 characters. Describe observations, not assumptions.
          </p>

          {error && (
            <p className="form-error" role="alert">
              {error}
            </p>
          )}

          <div className="modal-actions">
            <button
              type="button"
              className="button-secondary"
              onClick={onClose}
              disabled={busy}
            >
              Cancel
            </button>

            <button
              type="submit"
              className="button-primary"
              disabled={busy || !assetId}
            >
              {busy ? "Saving..." : "Save incident"}
              <ArrowRight size={16} />
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default function App({ session, onLogout, onNavigate }) {
  const [view, setView] = useState("incidents");

  const permissions = session.user.permissions || [];

  const canCreateIncident = permissions.includes("incident:create");

  const canManageTeam = permissions.includes("users:read");

  const [snapshot, setSnapshot] = useState({
    assets: [],
    incidents: [],
    demo: true,
  });

  const [selectedId, setSelectedId] = useState(null);
  const [detail, setDetail] = useState(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [query, setQuery] = useState("");

  const [showModal, setShowModal] = useState(false);
  const [saving, setSaving] = useState(false);
  const [modalError, setModalError] = useState("");

  const refresh = useCallback(async () => {
    const result = await api.bootstrap();

    setSnapshot(result);

    setSelectedId((previous) => previous || result.incidents[0]?.id || null);
  }, []);

  useEffect(() => {
    refresh()
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [refresh]);

  useEffect(() => {
    if (!selectedId) {
      setDetail(null);
      return;
    }

    let active = true;

    setDetail(null);

    api
      .getIncident(selectedId)
      .then((result) => {
        if (active) {
          setDetail(result);
        }
      })
      .catch((err) => {
        if (active) {
          setError(err.message);
        }
      });

    return () => {
      active = false;
    };
  }, [selectedId]);

  const assetsById = useMemo(() => {
    return Object.fromEntries(
      snapshot.assets.map((asset) => [asset.id, asset]),
    );
  }, [snapshot.assets]);

  const filteredIncidents = useMemo(() => {
    const search = query.toLowerCase().trim();

    return snapshot.incidents.filter((incident) =>
      [incident.id, incident.asset_id, incident.description]
        .join(" ")
        .toLowerCase()
        .includes(search),
    );
  }, [snapshot.incidents, query]);

  const siteCount = new Set(snapshot.assets.map((asset) => asset.site)).size;

  const openIncidentCount = snapshot.incidents.filter(
    (incident) => incident.status !== "CLOSED",
  ).length;

  const selectedIncident = detail?.incident || null;

  const selectedAsset = selectedIncident
    ? assetsById[selectedIncident.asset_id]
    : null;

  async function createIncident(payload) {
    setSaving(true);
    setModalError("");

    try {
      const created = await api.createIncident(payload);

      await refresh();

      setSelectedId(created.id);
      setView("incidents");

      setShowModal(false);
      setError("");
    } catch (err) {
      setModalError(err.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <Waves size={25} strokeWidth={2.2} />
          </div>

          <div>
            <strong>JALRAKSHAK</strong>
            <span>RESOLVE / FIELD DOSSIER</span>
          </div>
        </div>

        <div className="sidebar-section">
          <p className="sidebar-caption">WORKSPACE</p>

          <nav aria-label="Main navigation">
            <button
              type="button"
              className={view === "incidents" ? "nav-link active" : "nav-link"}
              onClick={() => setView("incidents")}
            >
              <ClipboardList size={18} />
              <span>Incident desk</span>
            </button>

            <button
              type="button"
              className={view === "assets" ? "nav-link active" : "nav-link"}
              onClick={() => setView("assets")}
            >
              <Database size={18} />
              <span>Asset registry</span>
            </button>

            <button
              type="button"
              className="nav-link"
              onClick={() => onNavigate("account")}
            >
              <span>My account</span>
            </button>

            <div className="sidebar-divider" />
            <p className="sidebar-caption">OPERATIONS</p>
            <button type="button" className={view === "recovery" ? "nav-link active" : "nav-link"} onClick={() => setView("recovery")}><ShieldCheck size={18}/><span>Correction & recovery</span></button>
            <button type="button" className={view === "evidence" ? "nav-link active" : "nav-link"} onClick={() => setView("evidence")}><BookOpen size={18}/><span>Evidence review</span></button>
            <button type="button" className={view === "voice" ? "nav-link active" : "nav-link"} onClick={() => setView("voice")}><Mic size={18}/><span>Gemini Live</span></button>
            <button type="button" className={view === "monitor" ? "nav-link active" : "nav-link"} onClick={() => setView("monitor")}><Activity size={18}/><span>Asset monitoring</span></button>
            {permissions.includes("maintenance:read") && <button type="button" className={view === "maintenance" ? "nav-link active" : "nav-link"} onClick={() => setView("maintenance")}><CalendarClock size={18}/><span>Maintenance plans</span></button>}
            <button type="button" className={view === "field" ? "nav-link active" : "nav-link"} onClick={() => setView("field")}><ScanLine size={18}/><span>Field tools</span></button>
            {permissions.includes("audit:read") && <button type="button" className={view === "audit" ? "nav-link active" : "nav-link"} onClick={() => setView("audit")}><ShieldAlert size={18}/><span>Audit log</span></button>}
            <div className="sidebar-divider" />
            <p className="sidebar-caption">ACCOUNT</p>
            {canManageTeam && (
              <button
                type="button"
                className="nav-link"
                onClick={() => onNavigate("team")}
              >
                <span>Team management</span>
              </button>
            )}
          </nav>
        </div>

        <div className="sidebar-bottom">
          <div className="sidebar-rule" />

          <div className="environment-indicator">
            <span className="environment-light" />
            LOCAL DEVELOPMENT
          </div>

          <p>Fictional field records. No physical equipment connected.</p>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-path">
            OPERATIONS
            <span>/</span>
            {({incidents:"INCIDENT DESK",assets:"ASSET REGISTRY",recovery:"CORRECTION & RECOVERY",evidence:"EVIDENCE REVIEW",voice:"GEMINI LIVE",monitor:"ASSET MONITORING",field:"FIELD TOOLS",audit:"AUDIT LOG"})[view]}
          </div>

          <div className="topbar-right">
            <span className="role-display">
              {session.user.username}
              {" · "}
              {session.user.role.toUpperCase()}
            </span>

            <button type="button" className="logout-button" onClick={onLogout}>
              Sign out
            </button>

            <div className="profile-mark">
              {session.user.username.slice(0, 2).toUpperCase()}
            </div>
          </div>
        </header>

        {(["incidents","assets"].includes(view)) && <section className="page-intro">
          <p className="eyebrow">FIELD OPERATIONS / SYSTEM 01</p>

          <div className="intro-heading">
            <div>
              <h1>
                Every incident
                <span> has a trail.</span>
              </h1>

              <p className="intro-subtitle">
                A connected workspace for equipment, field reports and
                accountable decisions.
              </p>
            </div>

            <button
              type="button"
              className="button-primary"
              disabled={!canCreateIncident || snapshot.assets.length === 0}
              onClick={() => {
                setModalError("");
                setShowModal(true);
              }}
            >
              <Plus size={17} />
              New field report
            </button>
          </div>
        </section>}

        {error && (
          <div className="error-banner" role="alert">
            <strong>Connection issue:</strong> {error}
          </div>
        )}

        {(["incidents","assets"].includes(view)) && <section className="metric-strip">
          <div className="metric">
            <span className="metric-label">REGISTERED EQUIPMENT</span>

            <div className="metric-value">
              {snapshot.assets.length.toString().padStart(2, "0")}
            </div>

            <span className="metric-note">Fictional pump records</span>
          </div>

          <div className="metric">
            <span className="metric-label">OPEN REPORTS</span>

            <div className="metric-value">
              {openIncidentCount.toString().padStart(2, "0")}
            </div>

            <span className="metric-note">Recorded incident entries</span>
          </div>

          <div className="metric">
            <span className="metric-label">REGISTERED SITES</span>

            <div className="metric-value">
              {siteCount.toString().padStart(2, "0")}
            </div>

            <span className="metric-note">Test locations</span>
          </div>
        </section>}

        {loading ? (
          <div className="loading-block">Loading the field workspace...</div>
        ) : view === "incidents" ? (
          <div className="workspace-grid">
            <section className="ledger-panel">
              <div className="section-heading">
                <div>
                  <p className="eyebrow">INCIDENT REGISTER</p>

                  <h2>Field reports</h2>
                </div>

                <span className="count-label">
                  {filteredIncidents.length} RECORDS
                </span>
              </div>

              <div className="search-field">
                <Search size={17} />

                <input
                  aria-label="Search incidents"
                  placeholder="Search reports or equipment"
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                />
              </div>

              <div className="incident-list">
                {filteredIncidents.length === 0 ? (
                  <div className="empty-register">
                    <FileClock size={27} />

                    <h3>No reports found.</h3>

                    <p>
                      {query
                        ? "Try a different search."
                        : "Create your first field report to begin the incident ledger."}
                    </p>
                  </div>
                ) : (
                  filteredIncidents.map((incident) => (
                    <button
                      type="button"
                      key={incident.id}
                      className={
                        selectedId === incident.id
                          ? "incident-item selected"
                          : "incident-item"
                      }
                      onClick={() => setSelectedId(incident.id)}
                    >
                      <div className="incident-item-top">
                        <span className="incident-number">
                          {shortId(incident.id)}
                        </span>

                        <ArrowRight size={16} />
                      </div>

                      <h3>
                        {incident.asset_id}
                        {" · "}
                        Field report
                      </h3>

                      <p>{incident.description}</p>

                      <div className="incident-item-bottom">
                        <Status status={incident.status} />

                        <span>{formatDate(incident.created_at)}</span>
                      </div>
                    </button>
                  ))
                )}
              </div>
            </section>

            <section className="dossier-panel">
              {!selectedIncident ? (
                <div className="dossier-empty">
                  <Layers3 size={36} />

                  <h2>
                    {selectedId
                      ? "Loading incident dossier..."
                      : "Select a field report."}
                  </h2>

                  <p>
                    Equipment identity, the original report and recorded events
                    will appear here.
                  </p>
                </div>
              ) : (
                <>
                  <div className="dossier-top">
                    <div>
                      <p className="eyebrow">ACTIVE CASE FILE</p>

                      <h2>
                        {selectedIncident.asset_id}
                        {" / "}
                        Incident dossier
                      </h2>
                    </div>

                    <Status status={selectedIncident.status} />
                  </div>

                  <div className="case-reference">
                    <span>REFERENCE</span>
                    <strong>{selectedIncident.id}</strong>
                  </div>

                  <div className="equipment-facts">
                    <div>
                      <span>EQUIPMENT MODEL</span>
                      <strong>{selectedAsset?.model || "—"}</strong>
                    </div>

                    <div>
                      <span>OPERATING SITE</span>
                      <strong>{selectedAsset?.site || "—"}</strong>
                    </div>

                    <div>
                      <span>SUPPLY GROUP</span>
                      <strong>{selectedAsset?.tank || "—"}</strong>
                    </div>
                  </div>

                  <div className="dossier-section">
                    <p className="eyebrow">01 / OPERATOR OBSERVATION</p>

                    <p className="report-quote">
                      “{selectedIncident.description}”
                    </p>

                    <p className="source-note">
                      Source: manually entered field report. No diagnosis has
                      been performed.
                    </p>
                  </div>

                  <div className="dossier-section">
                    <p className="eyebrow">02 / DECISION HISTORY</p>

                    <div className="timeline">
                      {detail?.events.map((event, index) => (
                        <div className="timeline-row" key={index}>
                          <span className="timeline-marker" />

                          <div>
                            <strong>{event.event_type}</strong>

                            <p>{event.description}</p>

                            <small>{formatDate(event.created_at)}</small>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="action-boundary">
                    <ShieldCheck size={21} />

                    <div>
                      <strong>No operational action issued</strong>

                      <p>
                        This report has not triggered an inventory reservation,
                        work order or AI recommendation.
                      </p>
                    </div>
                  </div>
                </>
              )}
            </section>
          </div>
        ) : view === "assets" ? (
          <section className="assets-panel">
            <div className="section-heading">
              <div>
                <p className="eyebrow">MASTER DATA / EQUIPMENT</p>

                <h2>Asset registry</h2>
              </div>

              <span className="count-label">SIMULATED RECORDS</span>
            </div>

            <div className="table-scroll">
              <table className="asset-table">
                <thead>
                  <tr>
                    <th>EQUIPMENT</th>
                    <th>SITE</th>
                    <th>SUPPLY GROUP</th>
                    <th>MODEL</th>
                    <th>REFERENCE PART</th>
                  </tr>
                </thead>

                <tbody>
                  {snapshot.assets.map((asset) => (
                    <tr key={asset.id}>
                      <td>
                        <strong>{asset.id}</strong>
                      </td>

                      <td>
                        <MapPin size={15} />
                        {asset.site}
                      </td>

                      <td>{asset.tank}</td>
                      <td>{asset.model}</td>
                      <td>
                        <code>{asset.bearing}</code>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        ) : (
          <section className="jr-module-host">
            {view === "recovery" && <CasePage incidents={snapshot.incidents} assets={snapshot.assets} user={session.user} />}
            {view === "evidence" && <EvidencePage incidents={snapshot.incidents} />}
            {view === "voice" && <VoicePage />}
            {view === "monitor" && <MonitoringPage assets={snapshot.assets} user={session.user} />}
            {view === "field" && <FieldToolsPage />}
            {view === "maintenance" && permissions.includes("maintenance:read") && <MaintenancePage assets={snapshot.assets} user={session.user}/>}
            {view === "audit" && permissions.includes("audit:read") && <AuditPage />}
          </section>
        )}

        <section className="system-footer-panel">
          <div className="system-icon">
            <Activity size={24} />
          </div>

          <div>
            <h3>Built for accountable operations.</h3>

            <p>
              Simulated data and read-only AI suggestions are clearly distinguished from
              approval-controlled local operations. Real-world device control is disabled.
            </p>
          </div>

          <div className="system-state">
            <CheckCircle2 size={15} />
            LOCAL PROTOTYPE
          </div>
        </section>

        <footer className="page-footer">
          <span>JALRAKSHAK RESOLVE / FIELD DOSSIER</span>

          <span>LOCAL DEVELOPMENT · SIMULATED DATA</span>
        </footer>
      </main>

      {showModal && (
        <NewReportModal
          assets={snapshot.assets}
          busy={saving}
          error={modalError}
          onClose={() => setShowModal(false)}
          onCreate={createIncident}
        />
      )}
    </div>
  );
}
