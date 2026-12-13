import type {
  Period,
  Source,
  Overview,
  Quality,
  AuditEntry,
  Schedule,
  History,
  Benchmark,
} from "./types";
import type { FhirResult } from "./api";
import {lazy,Suspense} from "react";
const ComparisonPanel=lazy(()=>import("./components/ComparisonPanel").then(m=>({default:m.ComparisonPanel})));
import { useEffect, useMemo, useRef, useState } from "react";
import {
  Activity,
  BarChart3,
  Building2,
  ClipboardList,
  Database,
  Download,
  FileText,
  HeartPulse,
  LayoutDashboard,
  Search,
  ShieldCheck,
  Stethoscope,
  Users,
  X,
  ChevronRight,
  ArrowUpRight,
  CheckCircle2,
  AlertCircle,
  RefreshCw,
  Plus,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
} from "recharts";
import { Button } from "./components/ui/button";
import {
  type Hospital,
  type Measure,
  type Performance,
  type Issue,
  type Initiative,
  formatValue as fv,
} from "./types";
import { createApiClient } from "./api";
import { Empty } from "./components/Empty";
import { ReportingCenter } from "./components/ReportingCenter";
import { InteropWorkspace } from "./components/InteropWorkspace";
const nav = [
  ["overview", "Executive overview", LayoutDashboard],
  ["clinical", "Clinical quality", Stethoscope],
  ["experience", "Patient experience", Users],
  ["benchmark", "Hospital benchmarking", BarChart3],
  ["governance", "Data governance", ShieldCheck],
  ["improvement", "Improvement workbench", ClipboardList],
  ["reports", "Reporting center", FileText],
  ["interoperability", "Interoperability lab", Activity],
  ["administration", "Administration", Database],
] as const;
const subtitles: Record<string, string> = {
  overview:
    "A clear view of quality, coverage and the next questions to investigate.",
  clinical: "Explore published clinical measures in their reporting context.",
  experience:
    "Understand the experience patients report, one measure at a time.",
  benchmark:
    "Compare the same measure, population context and reporting period.",
  governance:
    "Trace every result. Investigate exceptions. Preserve source meaning.",
  improvement: "Turn a supported finding into a documented test of change.",
  reports:
    "Prepare consistent, traceable reports for your next quality review.",
  interoperability: "Explore an isolated synthetic FHIR R4 resource workflow.",
  administration:
    "Review demonstration roles, reporting schedules and audit activity.",
};
export default function App() {
  const [page, setPage] = useState("overview"),
    [role, setRole] = useState("analyst"),
    [hospitals, setHospitals] = useState<Hospital[]>([]),
    [measures, setMeasures] = useState<Measure[]>([]),
    [periods, setPeriods] = useState<Period[]>([]),
    [ccn, setCcn] = useState("050133"),
    [state, setState] = useState("CA"),
    [system, setSystem] = useState(""),
    [category, setCategory] = useState(""),
    [period, setPeriod] = useState(""),
    [mid, setMid] = useState("READM_30_HF");
  const [records, setRecords] = useState<Performance[]>([]),
    [overview, setOverview] = useState<Overview | null>(null),
    [benchmark, setBenchmark] = useState<Benchmark | null>(null),
    [history, setHistory] = useState<History | null>(null),
    [quality, setQuality] = useState<Quality | null>(null),
    [initiatives, setInitiatives] = useState<Initiative[]>([]),
    [sources, setSources] = useState<Source[]>([]),
    [logs, setLogs] = useState<AuditEntry[]>([]),
    [schedules, setSchedules] = useState<Schedule[]>([]);
  const [catalogLoading, setCatalogLoading] = useState(true),
    [error, setError] = useState(""),
    [notice, setNotice] = useState(""),
    [refresh, setRefresh] = useState(0),
    [search, setSearch] = useState(""),
    [severity, setSeverity] = useState(""),
    [qOffset, setQOffset] = useState(0),
    [detail, setDetail] = useState<any>(null),
    [detailType, setDetailType] = useState(""),
    [resolution, setResolution] = useState(""),
    [peerMode, setPeerMode] = useState("state"),
    [peerText, setPeerText] = useState("050133,050335,050039,050772");

  const [fhir, setFhir] = useState(""),
    [fhirResult, setFhirResult] = useState<FhirResult | null>(null),
    [editing, setEditing] = useState<Initiative | null>(null),
    [title, setTitle] = useState(""),
    [target, setTarget] = useState(""),
    [hypothesis, setHypothesis] = useState(""),
    [owner, setOwner] = useState("quality_manager"),
    [status, setStatus] = useState("proposed"),
    [action, setAction] = useState(""),
    [due, setDue] = useState(""),
    [plan, setPlan] = useState(""),
    [doText, setDoText] = useState(""),
    [study, setStudy] = useState(""),
    [act, setAct] = useState(""),
    [saving, setSaving] = useState(false);
  const [scheduleKind, setScheduleKind] = useState("executive"),
    [cadence, setCadence] = useState("monthly"),
    [nextDue, setNextDue] = useState("");
  const dialog = useRef<HTMLDialogElement>(null);
  const [facilityLoading, setFacilityLoading] = useState(true);
  const loading = catalogLoading || facilityLoading;
  const client = useMemo(() => createApiClient(role), [role]);
  const api = client.json;
  const run = async (fn: () => Promise<void>) => {
    setError("");
    try {
      await fn();
    } catch (e) {
      setError((e as Error).message);
    }
  };
  useEffect(() => {
    let active = true;
    const controller = new AbortController();
    const api = createApiClient(role, controller.signal).json;
    setCatalogLoading(true);
    setError("");
    Promise.all([
      api<Hospital[]>("/hospitals?state=" + state),
      api<Measure[]>("/measures"),
      api<Period[]>("/periods"),
      api<Source[]>("/lineage"),
    ])
      .then(([h, m, p, s]) => {
        if (active) {
          setHospitals(h);
          setMeasures(m);
          setPeriods(p);
          setSources(s);
          if (!h.some((x: Hospital) => x.ccn === ccn)) setCcn(h[0]?.ccn || "");
        }
      })
      .catch((e) => active && setError(e.message))
      .finally(() => active && setCatalogLoading(false));
    return () => {
      active = false;
      controller.abort();
    };
  }, [state, role, refresh]);
  useEffect(() => {
    if (!ccn) return;
    let active = true;
    const controller = new AbortController();
    const api = createApiClient(role, controller.signal).json;
    setRecords([]);
    setOverview(null);
    setFacilityLoading(true);
    Promise.all([
      api<Performance[]>("/opportunities?ccn=" + ccn),
      api<Overview>("/overview?ccn=" + ccn),
      api<Initiative[]>("/initiatives"),
    ])
      .then(([r, o, i]) => {
        if (active) {
          setRecords(r);
          setOverview(o);
          setInitiatives(i);
        }
      })
      .catch((e) => active && setError(e.message))
      .finally(() => active && setFacilityLoading(false));
    return () => {
      active = false;
      controller.abort();
    };
  }, [ccn, refresh, role]);
  useEffect(() => {
    let active = true;
    const controller = new AbortController();
    const api = createApiClient(role, controller.signal).json;
    setBenchmark(null);
    setHistory(null);
    const p = new URLSearchParams({
      measure_id: mid,
      state: peerMode === "national" ? "" : state,
    });
    if (period) p.set("period_id", period);
    if (peerMode === "system")
      p.set("system", hospitals.find((h) => h.ccn === ccn)?.system || "");
    if (peerMode === "selected") p.set("ccns", peerText);
    Promise.all([
      api<Benchmark>("/benchmark?" + p),
      api<History>("/history?" + new URLSearchParams({ ccn, measure_id: mid })),
    ])
      .then(([b, h]) => {
        if (active) {
          setBenchmark(b);
          setHistory(h);
        }
      })
      .catch((e) => active && setError(e.message));
    return () => {
      active = false;
      controller.abort();
    };
  }, [mid, period, peerMode, peerText, ccn, state, refresh, role, hospitals]);
  useEffect(() => {
    if (page !== "governance") return;
    const controller = new AbortController();
    setQuality(null);
    createApiClient(role, controller.signal)
      .json<Quality>(
        "/quality?" +
          new URLSearchParams({
            severity,
            offset: String(qOffset),
            limit: "30",
          }),
      )
      .then(setQuality)
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      });
    return () => controller.abort();
  }, [page, severity, qOffset, refresh, role]);
  useEffect(() => {
    if (page === "interoperability" && !fhir)
      run(async () =>
        setFhir(JSON.stringify(await api("/fhir/sample"), null, 2)),
      );
    if (page === "administration")
      run(async () => {
        setSchedules(await api<Schedule[]>("/schedules"));
        setLogs(
          role === "administrator" ? await api<AuditEntry[]>("/audit") : [],
        );
      });
  }, [page, role, refresh]);
  useEffect(() => {
    if (detail && !dialog.current?.open) dialog.current?.showModal();
  }, [detail]);
  const hospital = hospitals.find((h) => h.ccn === ccn),
    measure = measures.find((m) => m.measure_id === mid),
    selected = records.find(
      (r) => r.measure_id === mid && (!period || r.period_id === period),
    );
  const filtered = records.filter(
    (r) =>
      (!category || r.category === category) &&
      (!period || r.period_id === period) &&
      (!search ||
        `${r.measure_id} ${r.measure_name}`
          .toLowerCase()
          .includes(search.toLowerCase())),
  );
  const scoped = records.filter((r) => !period || r.period_id === period);
  const scopedAvailable = scoped.filter((r) => r.value != null).length;
  const availableHospitals = hospitals.filter(
    (h) => !system || h.system === system,
  );
  const choices = measures.filter((m) =>
    page === "experience"
      ? m.category === "Patient experience"
      : page === "clinical"
        ? m.category !== "Patient experience"
        : true,
  );
  const switchPage = (p: string) => {
    setPage(p);
    setSearch("");
    if (p === "experience") setMid("H_HSP_RATING_9_10");
    if (p === "clinical") setMid("READM_30_HF");
    setError("");
  };
  const showRecord = (r: Performance) =>
    run(async () => {
      setDetailType("measure");
      setDetail({
        ...r,
        ...(await api<Record<string, unknown>>("/record/" + r.id)),
      });
      setResolution("");
    });
  const showIssue = (r: Issue) =>
    run(async () => {
      setDetailType("issue");
      setDetail(await api("/quality/" + r.id));
      setResolution(r.resolution || "");
    });
  const download = (path: string, name: string) =>
    run(async () => {
      setNotice("Preparing download…");
      await client.download(path, name);
      setNotice("Download prepared.");
    });
  const closeDetail = () => {
    dialog.current?.close();
    setDetail(null);
  };
  const startInitiative = (r?: Performance) => {
    setEditing(null);
    setTitle("");
    setTarget("");
    setHypothesis("");
    setAction("");
    setPlan("");
    setDoText("");
    setStudy("");
    setAct("");
    setDue("");
    setStatus("proposed");
    if (r) setMid(r.measure_id);
    setPage("improvement");
    closeDetail();
  };
  const saveInitiative = () =>
    run(async () => {
      if (!selected && !editing)
        throw new Error("Select a numeric baseline measure first.");
      setSaving(true);
      try {
        const payload = {
          title,
          ccn: editing?.ccn || ccn,
          measure_id: editing?.measure_id || mid,
          period_id: editing?.period_id || selected!.period_id,
          target: Number(target),
          hypothesis,
          owner_role: owner,
          status,
          actions: [
            ...(editing?.actions || []),
            ...(action
              ? [{ text: action, due_date: due || null, done: false }]
              : []),
          ],
          cycles: [
            ...(editing?.cycles || []),
            ...(plan ? [{ plan, do: doText, study, act }] : []),
          ],
        };
        await api<Initiative[]>(
          "/initiatives" + (editing ? "/" + editing.id : ""),
          {
            method: editing ? "PATCH" : "POST",
            body: JSON.stringify(payload),
          },
        );
        setNotice("Initiative saved with its published baseline.");
        setEditing(null);
        setTitle("");
        setAction("");
        setPlan("");
        setRefresh((x) => x + 1);
      } finally {
        setSaving(false);
      }
    });
  const editInitiative = (i: Initiative) => {
    setEditing(i);
    setTitle(i.title);
    setTarget(String(i.target));
    setHypothesis(i.hypothesis);
    setOwner(i.owner_role);
    setStatus(i.status);
    setAction("");
    setPlan("");
    setDoText("");
    setStudy("");
    setAct("");
  };
  const metricCard = (id: string, label: string) => {
    const r = records.find(
      (x) => x.measure_id === id && (!period || x.period_id === period),
    );
    return (
      <button
        key={id}
        className="metric"
        onClick={() => {
          if (r) {
            setMid(id);
            showRecord(r);
          }
        }}
        disabled={!r}
      >
        <span>{label}</span>
        <div className="metric-value">
          {fv(r?.value, r?.unit === "SIR" ? 3 : 1)}
          {r?.value != null && <small>{r.unit}</small>}
        </div>
        <div className="metric-meta">
          {r?.national != null ? (
            <>
              CMS national{" "}
              <b>
                {fv(r.national, 3)} {r.unit}
              </b>
            </>
          ) : (
            <>Published CMS measure</>
          )}
          <ChevronRight size={16} />
        </div>
        <span className="muted small">
          {r?.period_label || "No published result"}
        </span>
      </button>
    );
  };
  const measureTable = (data: Performance[]) => (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Measure / reporting period</th>
            <th>Hospital</th>
            <th>CMS national</th>
            <th>Gap</th>
            <th>Interpretation</th>
          </tr>
        </thead>
        <tbody>
          {data.map((r) => (
            <tr key={r.id}>
              <td>
                <button className="text-button" onClick={() => showRecord(r)}>
                  {r.measure_name}
                </button>
                <span className="subline">
                  {r.measure_id} · {r.period_label}
                </span>
              </td>
              <td className="numeric">
                {fv(r.value, 3)}{" "}
                <span className="muted">{r.value != null ? r.unit : ""}</span>
              </td>
              <td className="numeric">{fv(r.national, 3)}</td>
              <td className="numeric">
                {r.gap?.absolute != null
                  ? `${r.gap.absolute > 0 ? "+" : ""}${fv(r.gap.absolute, 3)} ${r.unit === "%" ? "pp" : r.unit}`
                  : "—"}
              </td>
              <td>
                <span
                  className={
                    "badge " +
                    (r.value == null
                      ? "neutral"
                      : r.gap?.unfavorable
                        ? "amber"
                        : "teal")
                  }
                >
                  {r.value == null
                    ? r.value_status
                    : r.gap?.unfavorable
                      ? "Investigate gap"
                      : r.gap?.absolute == null
                        ? "No reference"
                        : "At / favorable to US"}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {!data.length && (
        <Empty
          title="No measures match these filters"
          text="Choose another category or reporting period. Missing results are not replaced with zero."
        />
      )}
    </div>
  );
  return (
    <div className="app">
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-symbol">
            <Activity size={24} />
          </span>
          <div>
            CareMetrics<small>QUALITY INTELLIGENCE</small>
          </div>
        </div>
        <div className="workspace-label">ANALYTICS WORKSPACE</div>
        <nav aria-label="Main navigation">
          {nav.map(([id, label, Icon]) => (
            <button
              key={id}
              aria-current={page === id ? "page" : undefined}
              className={page === id ? "active" : ""}
              onClick={() => switchPage(id)}
            >
              <Icon size={18} />
              {label}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="source-mark">
            <ShieldCheck size={18} />
            <div>
              Public data. Traceable results.
              <small>CMS Provider Data Catalog</small>
            </div>
          </div>
          <p>
            Independent open-source initiative
            <br />
            Emily Mynhier
          </p>
        </div>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <div className="breadcrumb">
            CareMetrics <ChevronRight size={14} />{" "}
            <b>{nav.find((x) => x[0] === page)?.[1]}</b>
          </div>
          <div className="topbar-right">
            <span className="badge teal">LOCAL DEMONSTRATION</span>
            <label className="role-label">
              Role
              <select
                aria-label="Demonstration role"
                value={role}
                onChange={(e) => setRole(e.target.value)}
              >
                <option value="executive">Executive</option>
                <option value="analyst">Analyst</option>
                <option value="quality_manager">Quality manager</option>
                <option value="administrator">Administrator</option>
              </select>
            </label>
            <span className="avatar" aria-label="Emily Mynhier">
              EM
            </span>
          </div>
        </header>
        <main id="main">
          <div className="page-heading">
            <div>
              <p className="eyebrow">HOSPITAL QUALITY & PERFORMANCE</p>
              <h1>{nav.find((x) => x[0] === page)?.[1]}</h1>
              <p>{subtitles[page]}</p>
            </div>
            <Button
              variant="outline"
              onClick={() =>
                download(
                  "/reports/" +
                    (page === "governance"
                      ? "quality"
                      : page === "experience"
                        ? "experience"
                        : page === "improvement"
                          ? "initiative"
                          : "executive") +
                    "?ccn=" +
                    ccn,
                  "caremetrics-report.pdf",
                )
              }
            >
              <Download size={16} />
              Export hospital report
            </Button>
          </div>
          <div className="filters">
            <label>
              Geography
              <select
                aria-label="Geography"
                value={state}
                onChange={(e) => {
                  setState(e.target.value);
                  setSystem("");
                }}
              >
                <option value="CA">California</option>
                <option value="OR">Oregon</option>
                <option value="WA">Washington</option>
                <option value="">All US</option>
              </select>
            </label>
            <label>
              Verified system subset
              <select
                value={system}
                onChange={(e) => {
                  setSystem(e.target.value);
                  const h = hospitals.find(
                    (x) => !e.target.value || x.system === e.target.value,
                  );
                  if (h) setCcn(h.ccn);
                }}
              >
                <option value="">All systems</option>
                {["Adventist Health", "Enloe Health", "Kaiser Permanente"]
                  .filter((s) => hospitals.some((h) => h.system === s))
                  .map((s) => (
                    <option key={s}>{s}</option>
                  ))}
              </select>
            </label>
            <label className="hospital-filter">
              Hospital
              <select
                aria-label="Hospital"
                value={ccn}
                onChange={(e) => setCcn(e.target.value)}
              >
                {availableHospitals.map((h) => (
                  <option key={h.ccn} value={h.ccn}>
                    {h.name} · {h.ccn}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Reporting period
              <select
                value={period}
                onChange={(e) => setPeriod(e.target.value)}
              >
                <option value="">Latest by measure</option>
                {periods.map((p) => (
                  <option key={p.period_id} value={p.period_id}>
                    {p.label}
                  </option>
                ))}
              </select>
            </label>
            <Button
              variant="ghost"
              aria-label="Refresh data"
              onClick={() => setRefresh((n) => n + 1)}
            >
              <RefreshCw size={17} />
            </Button>
          </div>
          {error && (
            <div className="alert error" role="alert">
              <AlertCircle size={18} />
              <span>{error}</span>
              <Button variant="ghost" onClick={() => setRefresh((n) => n + 1)}>
                Retry
              </Button>
            </div>
          )}
          {notice && (
            <div className="notice" role="status">
              {notice}
              <button aria-label="Dismiss notice" onClick={() => setNotice("")}>
                <X size={14} />
              </button>
            </div>
          )}
          {loading && (
            <div className="loading" role="status">
              Loading validated CMS data…
            </div>
          )}
          {page === "overview" && (
            <>
              <div className="facility-banner">
                <div>
                  <Building2 size={20} />
                  <div>
                    <h2>{hospital?.name}</h2>
                    <p>
                      CCN {ccn} · {hospital?.city}, {hospital?.state} ·{" "}
                      {hospital?.hospital_type}
                    </p>
                  </div>
                </div>
                <span>
                  {hospital?.overall_rating != null ? (
                    <>
                      <b>{hospital.overall_rating} / 5</b> CMS overall star
                      rating
                    </>
                  ) : (
                    "CMS overall rating unavailable"
                  )}
                </span>
              </div>
              <div className="metrics">
                {metricCard("READM_30_HF", "Heart failure readmissions")}
                {metricCard("H_HSP_RATING_9_10", "Overall patient rating 9–10")}
                {metricCard("HAI_1_SIR", "Bloodstream infection SIR")}
                {metricCard("SEP_1", "Sepsis bundle compliance")}
              </div>
              <div className="two-col overview-grid">
                <div className="panel">
                  <div className="panel-heading">
                    <div>
                      <p className="eyebrow">REPORTING COVERAGE</p>
                      <h2>Know where the evidence is available</h2>
                    </div>
                    <strong className="coverage-value">
                      {fv(
                        scoped.length
                          ? (100 * scopedAvailable) / scoped.length
                          : null,
                      )}
                      %
                    </strong>
                  </div>
                  <p className="muted">
                    {scopedAvailable} numeric results across {scoped.length}{" "}
                    supported measure rows
                  </p>
                  <div className="coverage-list">
                    {[...new Set(scoped.map((r) => r.category))]
                      .map((category) => ({
                        category,
                        total: scoped.filter((r) => r.category === category)
                          .length,
                        available: scoped.filter(
                          (r) => r.category === category && r.value != null,
                        ).length,
                      }))
                      .map((c) => (
                        <button
                          key={c.category}
                          onClick={() => {
                            setCategory(c.category);
                            document
                              .getElementById("measure-table")
                              ?.scrollIntoView({ behavior: "smooth" });
                          }}
                        >
                          <span>{c.category}</span>
                          <div className="track">
                            <div
                              style={{
                                width: (100 * c.available) / c.total + "%",
                              }}
                            />
                          </div>
                          <b>
                            {c.available}/{c.total}
                          </b>
                        </button>
                      ))}
                  </div>
                  <p className="method-note">{overview?.scope}</p>
                </div>
                <div className="panel focus-panel">
                  <p className="eyebrow">ANALYST REVIEW</p>
                  <h2>
                    Start with a question,
                    <br />
                    then inspect the evidence.
                  </h2>
                  <p>
                    {scoped.filter((r) => r.gap?.unfavorable).length} supported
                    measures have a descriptive gap in the unfavorable direction
                    against an available CMS national reference.
                  </p>
                  <Button
                    onClick={() => {
                      setCategory("");
                      setSearch("");
                      document
                        .getElementById("measure-table")
                        ?.scrollIntoView({ behavior: "smooth" });
                    }}
                  >
                    Review measure-level findings <Search size={16} />
                  </Button>
                  <div className="focus-note">
                    <ShieldCheck size={20} />
                    <span>
                      Gaps identify questions for investigation. They do not
                      establish cause or statistical significance.
                    </span>
                  </div>
                </div>
              </div>
              <div className="panel" id="measure-table">
                <div className="panel-heading">
                  <div>
                    <p className="eyebrow">MEASURE EXPLORER</p>
                    <h2>Published performance and context</h2>
                  </div>
                  <div className="inline-controls">
                    <label className="sr-only" htmlFor="category">
                      Measure category
                    </label>
                    <select
                      id="category"
                      value={category}
                      onChange={(e) => setCategory(e.target.value)}
                    >
                      <option value="">All categories</option>
                      {[...new Set(measures.map((m) => m.category))].map(
                        (c) => (
                          <option key={c}>{c}</option>
                        ),
                      )}
                    </select>
                    <input
                      aria-label="Search measures"
                      placeholder="Search measures"
                      value={search}
                      onChange={(e) => setSearch(e.target.value)}
                    />
                  </div>
                </div>
                {measureTable(filtered)}
              </div>
            </>
          )}
          {["clinical", "experience", "benchmark"].includes(page) && (
            <Suspense fallback={<p role="status">Loading comparison workspace…</p>}><ComparisonPanel
              benchmark={benchmark}
              history={history}
              measure={measure}
              selected={selected}
              mid={mid}
              setMid={setMid}
              choices={choices}
              peerMode={peerMode}
              setPeerMode={setPeerMode}
              state={state}
              peerText={peerText}
              setPeerText={setPeerText}
              showRecord={showRecord}
              setCcn={setCcn}
              setState={setState}
            /></Suspense>
          )}
          {page === "governance" && (
            <>
              <div className="metrics">
                <div className="metric">
                  <span>Quarantined findings</span>
                  <div className="metric-value">
                    {quality?.summary
                      ?.filter((s) => s.severity === "error")
                      .reduce((a, b) => a + b.n, 0)
                      .toLocaleString() || "0"}
                  </div>
                  <small>Error-level records excluded from analytics</small>
                </div>
                <div className="metric">
                  <span>Non-reporting findings</span>
                  <div className="metric-value">
                    {quality?.summary
                      ?.filter((s) => s.severity === "info")
                      .reduce((a, b) => a + b.n, 0)
                      .toLocaleString() || "0"}
                  </div>
                  <small>Nulls preserved with original source text</small>
                </div>
                <div className="metric">
                  <span>Source distributions</span>
                  <div className="metric-value">{sources.length}</div>
                  <small>Immutable, checksummed snapshots</small>
                </div>
                <div className="metric">
                  <span>Rule groups with findings</span>
                  <div className="metric-value">
                    {quality?.summary?.length || 0}
                  </div>
                  <small>Counts reflect findings, not pass rates</small>
                </div>
              </div>
              <div className="panel">
                <div className="panel-heading">
                  <div>
                    <h2>Investigation queue</h2>
                    <p className="muted">
                      Expected suppression is informational. Inspect an
                      exception before assigning a disposition.
                    </p>
                  </div>
                  <label>
                    Severity
                    <select
                      value={severity}
                      onChange={(e) => {
                        setSeverity(e.target.value);
                        setQOffset(0);
                      }}
                    >
                      <option value="">All severities</option>
                      <option value="error">Error / quarantined</option>
                      <option value="warning">Warning</option>
                      <option value="info">Informational / unavailable</option>
                    </select>
                  </label>
                </div>
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Rule</th>
                        <th>CCN / measure</th>
                        <th>Finding</th>
                        <th>Disposition</th>
                        <th>Source row</th>
                      </tr>
                    </thead>
                    <tbody>
                      {quality?.rows?.map((q: Issue) => (
                        <tr key={q.id}>
                          <td>
                            <button
                              className="text-button"
                              onClick={() => showIssue(q)}
                            >
                              {q.rule}
                            </button>
                            <span
                              className={
                                "badge " +
                                (q.severity === "error"
                                  ? "red"
                                  : q.severity === "warning"
                                    ? "amber"
                                    : "neutral")
                              }
                            >
                              {q.severity}
                            </span>
                          </td>
                          <td>
                            {q.ccn || "Dataset"}
                            <span className="subline">{q.measure_id}</span>
                          </td>
                          <td>{q.message}</td>
                          <td>{q.status}</td>
                          <td>{q.source_row || "Metadata"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <div className="pagination">
                  <Button
                    variant="outline"
                    disabled={!qOffset}
                    onClick={() => setQOffset(Math.max(0, qOffset - 30))}
                  >
                    Previous
                  </Button>
                  <span>
                    {qOffset + 1}–{Math.min(qOffset + 30, quality?.total || 0)}{" "}
                    of {quality?.total?.toLocaleString()}
                  </span>
                  <Button
                    variant="outline"
                    disabled={qOffset + 30 >= (quality?.total || 0)}
                    onClick={() => setQOffset((n) => n + 30)}
                  >
                    Next
                  </Button>
                </div>
              </div>
              <div className="panel">
                <h2>Source lineage and freshness</h2>
                <p className="muted">
                  Retrieval time is distinct from the observation period. Older
                  annual program releases can be expected.
                </p>
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>CMS dataset</th>
                        <th>Released</th>
                        <th>Retrieved UTC</th>
                        <th>Source rows</th>
                        <th>SHA-256</th>
                      </tr>
                    </thead>
                    <tbody>
                      {sources.map((s) => (
                        <tr key={s.snapshot_id}>
                          <td>
                            <a
                              href={s.landing_page}
                              target="_blank"
                              rel="noreferrer"
                            >
                              {s.title}
                            </a>
                          </td>
                          <td>{s.released}</td>
                          <td>{s.retrieved_at?.slice(0, 19)}</td>
                          <td>{s.rows.toLocaleString()}</td>
                          <td>
                            <button
                              title={s.sha256}
                              className="text-button mono"
                              onClick={() => {
                                setDetailType("source");
                                setDetail(s);
                              }}
                            >
                              {s.sha256.slice(0, 12)}…
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
          {page === "improvement" && (
            <>
              <div className="alert">
                <HeartPulse size={19} />
                <span>
                  Demonstration workflow. All interventions and targets are
                  proposed analytical hypotheses; actual patient outcomes are
                  not evaluated.
                </span>
              </div>
              <div className="two-col">
                <form
                  className="panel"
                  onSubmit={(e) => {
                    e.preventDefault();
                    saveInitiative();
                  }}
                >
                  <div className="panel-heading">
                    <h2>
                      {editing
                        ? "Edit initiative"
                        : "Create an improvement initiative"}
                    </h2>
                    {editing && (
                      <Button
                        type="button"
                        variant="ghost"
                        onClick={() => startInitiative()}
                      >
                        New initiative
                      </Button>
                    )}
                  </div>
                  <label>
                    Baseline measure
                    <select
                      value={editing?.measure_id || mid}
                      disabled={!!editing}
                      onChange={(e) => setMid(e.target.value)}
                    >
                      {records
                        .filter((r) => r.value != null)
                        .map((r) => (
                          <option value={r.measure_id} key={r.id}>
                            {r.measure_name}
                          </option>
                        ))}
                    </select>
                  </label>
                  <p className="baseline">
                    Published baseline{" "}
                    <b>
                      {fv(editing?.baseline ?? selected?.value, 3)}{" "}
                      {selected?.unit}
                    </b>
                    <small>
                      {editing?.period_id || selected?.period_label}
                    </small>
                  </p>
                  <label>
                    Initiative title
                    <input
                      required
                      minLength={5}
                      value={title}
                      onChange={(e) => setTitle(e.target.value)}
                    />
                  </label>
                  <div className="form-row">
                    <label>
                      Proposed target
                      <input
                        required
                        type="number"
                        step="any"
                        value={target}
                        onChange={(e) => setTarget(e.target.value)}
                      />
                    </label>
                    <label>
                      Demonstration owner
                      <select
                        value={owner}
                        onChange={(e) => setOwner(e.target.value)}
                      >
                        <option value="quality_manager">Quality manager</option>
                        <option value="analyst">Analyst</option>
                        <option value="administrator">Administrator</option>
                      </select>
                    </label>
                  </div>
                  <label>
                    Hypothesis / potential contributing factors
                    <textarea
                      required
                      minLength={10}
                      value={hypothesis}
                      onChange={(e) => setHypothesis(e.target.value)}
                      placeholder="Describe a question to investigate, not a proven cause."
                    />
                  </label>
                  <label>
                    Status
                    <select
                      value={status}
                      onChange={(e) => setStatus(e.target.value)}
                    >
                      {["proposed", "active", "studying", "closed"].map((x) => (
                        <option key={x}>{x}</option>
                      ))}
                    </select>
                  </label>
                  <div className="form-row">
                    <label>
                      Add action / milestone
                      <input
                        value={action}
                        minLength={3}
                        onChange={(e) => setAction(e.target.value)}
                      />
                    </label>
                    <label>
                      Due date
                      <input
                        type="date"
                        value={due}
                        onChange={(e) => setDue(e.target.value)}
                      />
                    </label>
                  </div>
                  {editing?.actions.map((a, i) => (
                    <label className="check-label" key={i}>
                      <input
                        type="checkbox"
                        checked={a.done}
                        onChange={(e) =>
                          setEditing({
                            ...editing,
                            actions: editing.actions.map((x, j) =>
                              j === i ? { ...x, done: e.target.checked } : x,
                            ),
                          })
                        }
                      />
                      {a.text} · {a.due_date || "No due date"}
                    </label>
                  ))}
                  <h3>Add a PDSA cycle</h3>
                  {[
                    ["Plan", plan, setPlan],
                    ["Do", doText, setDoText],
                    ["Study", study, setStudy],
                    ["Act", act, setAct],
                  ].map(([label, value, setter]: any) => (
                    <label key={label}>
                      {label}
                      <textarea
                        value={value}
                        onChange={(e) => setter(e.target.value)}
                      />
                    </label>
                  ))}
                  <Button
                    type="submit"
                    disabled={
                      role === "executive" ||
                      saving ||
                      (!editing && selected?.value == null)
                    }
                  >
                    <Plus size={16} />
                    {saving ? "Saving…" : "Save initiative"}
                  </Button>
                  {role === "executive" && (
                    <p className="muted">
                      Executive role has read-only access.
                    </p>
                  )}
                </form>
                <div>
                  <div className="panel">
                    <h2>Initiative register</h2>
                    <p className="muted">
                      {initiatives.filter((i) => i.ccn === ccn).length}{" "}
                      initiatives for CCN {ccn}
                    </p>
                    {initiatives
                      .filter((i) => i.ccn === ccn)
                      .map((i) => (
                        <article className="initiative" key={i.id}>
                          <span className="badge teal">{i.status}</span>
                          <h3>{i.title}</h3>
                          <p>{i.hypothesis}</p>
                          <dl>
                            <dt>Published baseline</dt>
                            <dd>{fv(i.baseline, 3)}</dd>
                            <dt>Proposed target</dt>
                            <dd>{fv(i.target, 3)}</dd>
                            <dt>Owner</dt>
                            <dd>{i.owner_role.replace("_", " ")}</dd>
                            <dt>Actions / PDSA cycles</dt>
                            <dd>
                              {i.actions.length} / {i.cycles.length}
                            </dd>
                          </dl>
                          {i.cycles.map((c, j) => (
                            <details key={j}>
                              <summary>PDSA cycle {j + 1}</summary>
                              {Object.entries(c).map(([k, v]) => (
                                <p key={k}>
                                  <b>{k.toUpperCase()}</b> {v || "Not recorded"}
                                </p>
                              ))}
                            </details>
                          ))}
                          <Button
                            variant="outline"
                            onClick={() => editInitiative(i)}
                          >
                            Edit and track progress
                          </Button>
                        </article>
                      ))}
                    {!initiatives.some((i) => i.ccn === ccn) && (
                      <Empty
                        title="No initiatives recorded yet"
                        text="Select a published numeric baseline and document the first question to investigate."
                      />
                    )}
                  </div>
                  <div className="panel">
                    <h2>Follow-up evidence</h2>
                    <p>
                      Use Clinical quality to inspect subsequent comparable
                      reporting periods. The initial snapshot does not support a
                      before-and-after claim.
                    </p>
                    <p className="method-note">
                      PDSA structure informed by AHRQ. This workbench records
                      local demonstration activity only.
                    </p>
                  </div>
                </div>
              </div>
            </>
          )}
          {page === "reports" && (
            <ReportingCenter ccn={ccn} state={state} download={download} />
          )}
          {page === "interoperability" && (
            <InteropWorkspace
              role={role}
              fhir={fhir}
              setFhir={setFhir}
              fhirResult={fhirResult}
              validate={() =>
                run(async () =>
                  setFhirResult(
                    await api<FhirResult>("/fhir/validate", {
                      method: "POST",
                      body: JSON.stringify(JSON.parse(fhir)),
                    }),
                  ),
                )
              }
              reset={() =>
                run(async () => {
                  setFhir(JSON.stringify(await api("/fhir/sample"), null, 2));
                  setFhirResult(null);
                })
              }
            />
          )}
          {page === "administration" && (
            <>
              <div className="panel">
                <h2>Demonstration access model</h2>
                <p>
                  The role selector demonstrates server-enforced permissions. It
                  is not identity verification. The role header and optional
                  shared tokens are local demonstration controls. Hosting
                  requires a separate identity provider, individual accounts and
                  a production security review.
                </p>
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Role</th>
                        <th>Analytics and reports</th>
                        <th>QI / governance / FHIR</th>
                        <th>Audit and schedules</th>
                      </tr>
                    </thead>
                    <tbody>
                      {[
                        "executive",
                        "analyst",
                        "quality_manager",
                        "administrator",
                      ].map((r) => (
                        <tr key={r}>
                          <td>{r.replace("_", " ")}</td>
                          <td>Read and export</td>
                          <td>
                            {r === "executive"
                              ? "Read only"
                              : "Create and update"}
                          </td>
                          <td>
                            {r === "administrator" ? "Manage" : "Restricted"}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
              <div className="two-col">
                <form
                  className="panel"
                  onSubmit={(e) => {
                    e.preventDefault();
                    run(async () => {
                      await api<Schedule[]>("/schedules", {
                        method: "POST",
                        body: JSON.stringify({
                          report_type: scheduleKind,
                          cadence,
                          recipient_roles: ["executive", "quality_manager"],
                          next_due: nextDue,
                        }),
                      });
                      setRefresh((x) => x + 1);
                      setNotice(
                        "Report schedule registered. Run the documented scheduler to generate due files.",
                      );
                    });
                  }}
                >
                  <h2>Report schedule register</h2>
                  <p className="muted">
                    The local scheduler generates due reports to disk. Recipient
                    roles are documentation only; no email is sent.
                  </p>
                  <label>
                    Report type
                    <select
                      value={scheduleKind}
                      onChange={(e) => setScheduleKind(e.target.value)}
                    >
                      {[
                        "executive",
                        "benchmark",
                        "experience",
                        "quality",
                        "initiative",
                      ].map((x) => (
                        <option key={x}>{x}</option>
                      ))}
                    </select>
                  </label>
                  <div className="form-row">
                    <label>
                      Cadence
                      <select
                        value={cadence}
                        onChange={(e) => setCadence(e.target.value)}
                      >
                        <option>monthly</option>
                        <option>weekly</option>
                      </select>
                    </label>
                    <label>
                      Next due date
                      <input
                        required
                        type="date"
                        value={nextDue}
                        onChange={(e) => setNextDue(e.target.value)}
                      />
                    </label>
                  </div>
                  <Button disabled={role !== "administrator"}>
                    Register schedule
                  </Button>
                  {schedules.map((s) => (
                    <div className="mapping" key={s.id}>
                      <b>{s.report_type}</b>
                      <span>
                        {s.cadence} / {s.next_due}
                      </span>
                      <small>{s.recipient_roles}</small>
                    </div>
                  ))}
                </form>
                <div className="panel">
                  <h2>Audit activity</h2>
                  {role !== "administrator" ? (
                    <Empty
                      title="Administrator access required"
                      text="Choose the Administrator demonstration role to inspect audit activity."
                    />
                  ) : (
                    <div className="audit-list">
                      {logs.map((l) => (
                        <div key={l.id}>
                          <b>{l.action}</b>
                          <span>
                            {l.role} · {l.timestamp.slice(0, 19)} UTC
                          </span>
                          <small>{l.detail || l.object_id}</small>
                        </div>
                      ))}
                      {!logs.length && (
                        <p>No recorded mutations or report exports yet.</p>
                      )}
                    </div>
                  )}
                  <a
                    className="text-link"
                    href="/docs"
                    target="_blank"
                    rel="noreferrer"
                  >
                    Explore OpenAPI documentation <ArrowUpRight size={14} />
                  </a>
                </div>
              </div>
            </>
          )}
          <footer className="page-footer">
            <span>
              Source: CMS Provider Data Catalog · Public facility aggregates
            </span>
            <span>
              Independent analysis. Not affiliated with or endorsed by Adventist
              Health.
            </span>
          </footer>
        </main>
      </div>
      <dialog ref={dialog} onCancel={closeDetail} className="detail-dialog">
        <div className="dialog-header">
          <div>
            <p className="eyebrow">
              {detailType === "issue"
                ? "GOVERNANCE INVESTIGATION"
                : detailType === "source"
                  ? "SOURCE LINEAGE"
                  : "MEASURE RECORD"}
            </p>
            <h2>
              {detail?.measure_name || detail?.title || detail?.measure_id}
            </h2>
          </div>
          <Button
            variant="ghost"
            aria-label="Close details"
            onClick={closeDetail}
          >
            <X size={22} />
          </Button>
        </div>
        {detail && (
          <div className="dialog-body">
            {detailType === "measure" && (
              <>
                <div className="compare-metrics">
                  <div>
                    <span>Published result</span>
                    <strong>
                      {fv(detail.value, 3)}{" "}
                      {detail.value != null ? detail.unit : ""}
                    </strong>
                  </div>
                  <div>
                    <span>Value status</span>
                    <strong className="status-value">
                      {detail.value_status}
                    </strong>
                  </div>
                </div>
                <p>{detail.definition}</p>
                <dl>
                  <dt>Reporting period</dt>
                  <dd>{detail.period_label}</dd>
                  <dt>Desirable direction</dt>
                  <dd>{detail.direction}</dd>
                  <dt>CMS comparison</dt>
                  <dd>{detail.comparison || "Not provided"}</dd>
                  <dt>Source denominator / sample</dt>
                  <dd>{detail.denominator || "Not provided"}</dd>
                  <dt>Footnotes</dt>
                  <dd>{detail.footnote_text || "None in this row"}</dd>
                  <dt>Source CSV row</dt>
                  <dd>{detail.source_row}</dd>
                </dl>
                <Button
                  disabled={detail.value == null || role === "executive"}
                  onClick={() => startInitiative(detail)}
                >
                  Create investigation initiative
                </Button>
              </>
            )}
            {detailType === "issue" && (
              <>
                <span
                  className={
                    "badge " + (detail.severity === "error" ? "red" : "neutral")
                  }
                >
                  {detail.severity} · {detail.rule}
                </span>
                <p>{detail.message}</p>
                <p>
                  CCN {detail.ccn || "Dataset"} · Row {detail.source_row}
                </p>
                <label>
                  Resolution / review note
                  <textarea
                    value={resolution}
                    onChange={(e) => setResolution(e.target.value)}
                  />
                </label>
                <div className="inline-controls">
                  <Button
                    disabled={role === "executive" || resolution.length < 5}
                    onClick={() =>
                      run(async () => {
                        await api("/quality/" + detail.id, {
                          method: "PATCH",
                          body: JSON.stringify({
                            status: "acknowledged",
                            resolution,
                          }),
                        });
                        closeDetail();
                        setRefresh((x) => x + 1);
                        setNotice(
                          "Review disposition saved. Raw data and analytic inclusion are unchanged.",
                        );
                      })
                    }
                  >
                    Acknowledge finding
                  </Button>
                  <Button
                    variant="outline"
                    disabled={role === "executive" || resolution.length < 5}
                    onClick={() =>
                      run(async () => {
                        await api("/quality/" + detail.id, {
                          method: "PATCH",
                          body: JSON.stringify({
                            status: "resolved",
                            resolution,
                          }),
                        });
                        closeDetail();
                        setRefresh((x) => x + 1);
                      })
                    }
                  >
                    Mark reviewed / resolved
                  </Button>
                </div>
                <p className="method-note">
                  Resolution documents investigation; it does not release
                  quarantined rows or replace source values.
                </p>
              </>
            )}
            {detailType === "source" && (
              <dl>
                <dt>Dataset</dt>
                <dd>{detail.dataset_id}</dd>
                <dt>Source rows</dt>
                <dd>{detail.rows}</dd>
                <dt>Retrieved UTC</dt>
                <dd>{detail.retrieved_at}</dd>
                <dt>Release date</dt>
                <dd>{detail.released}</dd>
              </dl>
            )}
            <h3>Provenance</h3>
            <p className="mono hash">SHA-256 {detail.sha256}</p>
            <a
              className="text-link"
              href={detail.url}
              target="_blank"
              rel="noreferrer"
            >
              Open original CMS distribution <ArrowUpRight size={14} />
            </a>
            {detail.payload && (
              <details>
                <summary>Original source fields</summary>
                <pre>{JSON.stringify(JSON.parse(detail.payload), null, 2)}</pre>
              </details>
            )}
          </div>
        )}
      </dialog>
    </div>
  );
}
