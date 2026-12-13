import { useState } from "react";
import { ArrowUpRight } from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { Button } from "./ui/button";
import { Empty } from "./Empty";
import {
  formatValue as fv,
  type Benchmark,
  type History,
  type Measure,
  type Performance,
} from "../types";
type Props = {
  benchmark: Benchmark | null;
  history: History | null;
  measure: Measure | undefined;
  selected: Performance | undefined;
  mid: string;
  setMid: (v: string) => void;
  choices: Measure[];
  peerMode: string;
  setPeerMode: (v: string) => void;
  state: string;
  peerText: string;
  setPeerText: (v: string) => void;
  showRecord: (r: Performance) => Promise<void>;
  setCcn: (v: string) => void;
  setState: (v: string) => void;
};
export function ComparisonPanel({
  benchmark,
  history,
  measure,
  selected,
  mid,
  setMid,
  choices,
  peerMode,
  setPeerMode,
  state,
  peerText,
  setPeerText,
  showRecord,
  setCcn,
  setState,
}: Props) {
  const [sort, setSort] = useState<"asc" | "desc">("asc");
  const [tableLimit, setTableLimit] = useState(30);

  const peers = benchmark?.rows || [],
    valid = peers.filter(
      (r): r is typeof r & { value: number } => r.value != null,
    ),
    sorted = [...peers].sort((a, b) =>
      a.value == null
        ? b.value == null
          ? 0
          : 1
        : b.value == null
          ? -1
          : sort === "asc"
            ? a.value - b.value
            : b.value - a.value,
    );
  const nat = benchmark?.official?.find((r) => r.geography === "US");
  const bins = valid.length
    ? Array.from({ length: 8 }, (_, i) => {
        const min = Math.min(...valid.map((r) => r.value)),
          max = Math.max(...valid.map((r) => r.value)),
          w = (max - min || 1) / 8,
          lo = min + i * w,
          hi = lo + w;
        return {
          label: `${fv(lo, 1)}–${fv(hi, 1)}`,
          count: valid.filter(
            (r) => r.value >= lo && (i === 7 ? r.value <= hi : r.value < hi),
          ).length,
        };
      })
    : [];
  return (
    <>
      <div className="measure-select">
        <label>
          Measure
          <select
            value={mid}
            onChange={(e) => {
              setMid(e.target.value);
              setTableLimit(30);
            }}
          >
            {choices.map((m) => (
              <option key={m.measure_id} value={m.measure_id}>
                {m.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Comparison cohort
          <select
            value={peerMode}
            onChange={(e) => setPeerMode(e.target.value)}
          >
            <option value="state">{state} hospitals</option>
            <option value="national">All US hospitals</option>
            <option value="selected">Selected CCNs</option>
            <option value="system">Verified system subset</option>
          </select>
        </label>
      </div>
      {peerMode === "selected" && (
        <label className="block">
          Peer CMS Certification Numbers
          <input
            value={peerText}
            onChange={(e) => setPeerText(e.target.value)}
            placeholder="050133,050039"
          />
        </label>
      )}
      <div className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">
              {measure?.category} / {mid}
            </p>
            <h2>{measure?.name}</h2>
          </div>
          <span className="badge teal">
            {measure?.direction === "higher" ? "Higher" : "Lower"} is favorable
          </span>
        </div>
        <p className="muted">
          {benchmark?.period_id?.replace("_", " to ")} · Unit: {measure?.unit}
        </p>
        <div className="compare-metrics">
          <div>
            <span>Selected hospital</span>
            <strong>
              {fv(selected?.value, 3)}{" "}
              <small>{selected?.value != null ? measure?.unit : ""}</small>
            </strong>
            {selected && (
              <button
                className="text-button"
                onClick={() => showRecord(selected)}
              >
                Inspect source record
              </button>
            )}
          </div>
          <div>
            <span>Selected cohort mean</span>
            <strong>{fv(benchmark?.statistics?.mean, 3)}</strong>
            <small>
              {benchmark?.statistics?.n || 0} numeric facilities · Unweighted
            </small>
          </div>
          <div>
            <span>Official CMS national</span>
            <strong>{fv(nat?.value, 3)}</strong>
            <small>Exact reporting period</small>
          </div>
        </div>
        <p className="method-note">
          {benchmark?.method}{" "}
          {benchmark?.official?.some((r) => r.geography === state)
            ? `Official CMS ${state}: ${fv(benchmark.official.find((r) => r.geography === state)?.value, 3)} ${measure?.unit}.`
            : "An official state rate is not available for every measure."}
        </p>
      </div>
      <div className="two-col">
        <div className="panel">
          <h2>Facility distribution</h2>
          <p className="muted small">
            Number of hospitals by published value · {measure?.unit}
          </p>
          {bins.length ? (
            <ResponsiveContainer width="100%" height={240}>
              <BarChart
                data={bins}
                margin={{ top: 12, right: 10, left: 0, bottom: 15 }}
              >
                <CartesianGrid vertical={false} stroke="#e7edf1" />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar
                  dataKey="count"
                  name="Hospitals"
                  fill="#087f83"
                  radius={[2, 2, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <Empty
              title="No numeric results"
              text="Select a measure and reporting period with reported scores."
            />
          )}
        </div>
        <div className="panel">
          <h2>Historical comparability</h2>
          <p>{history?.message}</p>
          <div className="history-list">
            {history?.rows?.map((r) => (
              <div key={r.period_id}>
                <span>
                  {r.start_date || r.period_id} to {r.end_date || "fiscal year"}
                </span>
                <b>
                  {fv(r.value, 3)} {r.unit}
                </b>
              </div>
            ))}
          </div>
          <p className="method-note">
            {history?.spc?.reason ||
              "Review specification stability before interpreting historical changes."}
          </p>
          <a
            href={measure?.methodology_url}
            target="_blank"
            rel="noreferrer"
            className="text-link"
          >
            CMS definitions and methodology <ArrowUpRight size={14} />
          </a>
        </div>
      </div>
      <div className="panel">
        <div className="panel-heading">
          <div>
            <h2>Peer comparison</h2>
            <p className="muted">
              Descriptive comparisons; differences do not establish statistical
              significance.
            </p>
          </div>
          <Button
            variant="outline"
            onClick={() => setSort(sort === "asc" ? "desc" : "asc")}
          >
            Sort value {sort === "asc" ? "descending" : "ascending"}
          </Button>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Hospital / CCN</th>
                <th>Value</th>
                <th>Gap to cohort mean</th>
                <th>Favorable percentile</th>
                <th>CMS comparison</th>
              </tr>
            </thead>
            <tbody>
              {sorted.slice(0, tableLimit).map((r) => (
                <tr key={r.ccn}>
                  <td>
                    <button
                      className="text-button"
                      onClick={() => {
                        setCcn(r.ccn);
                        if (r.state !== state) setState(r.state);
                      }}
                    >
                      {r.hospital_name}
                    </button>
                    <span className="subline">
                      {r.ccn} · {r.hospital_type}
                    </span>
                  </td>
                  <td className="numeric">{fv(r.value, 3)}</td>
                  <td className="numeric">{fv(r.gap.absolute, 3)}</td>
                  <td className="numeric">
                    {fv(r.percentile, 1)}
                    {r.percentile != null ? "%" : ""}
                  </td>
                  <td>
                    {r.comparison || r.value_status}
                    {r.outlier && (
                      <span className="badge amber">Descriptive outlier</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {sorted.length > tableLimit && (
          <Button variant="ghost" onClick={() => setTableLimit((n) => n + 50)}>
            Show 50 more hospitals
          </Button>
        )}
        <p className="method-note">
          {benchmark?.percentile_method} Mixed hospital types are shown
          explicitly; refine CCNs for clinically appropriate peers.
        </p>
      </div>
    </>
  );
}
