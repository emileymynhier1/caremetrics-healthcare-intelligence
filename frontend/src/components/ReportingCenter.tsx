import { FileText, Download } from "lucide-react";
import { Button } from "./ui/button";
export function ReportingCenter({
  ccn,
  state,
  download,
}: {
  ccn: string;
  state: string;
  download: (path: string, name: string) => Promise<void>;
}) {
  return (
    <>
      <div className="report-grid">
        {[
          [
            "executive",
            "Executive quality performance",
            "Hospital measures, coverage, benchmark context and follow-up.",
          ],
          [
            "benchmark",
            "Hospital benchmarking",
            "Comparable-period values with empirical and official references.",
          ],
          [
            "experience",
            "Patient experience",
            "Published HCAHPS favorable-response measures and definitions.",
          ],
          [
            "quality",
            "Data quality assessment",
            "Validation findings, investigation queue and operational implications.",
          ],
          [
            "initiative",
            "Improvement initiatives",
            "Baselines, proposed targets, actions and recorded PDSA cycles.",
          ],
        ].map(([kind, t, desc]) => (
          <article className="panel report-card" key={kind}>
            <FileText size={26} />
            <h2>{t}</h2>
            <p>{desc}</p>
            <Button
              variant="outline"
              onClick={() =>
                download(
                  "/reports/" + kind + "?ccn=" + ccn,
                  `caremetrics-${kind}.pdf`,
                )
              }
            >
              <Download size={16} />
              Download PDF
            </Button>
          </article>
        ))}
      </div>
      <div className="panel">
        <h2>Measure-level exports</h2>
        <p>
          Includes CCN, units, reporting dates, raw missing-value text, source
          snapshot and row number. Values come from the validated analytics
          layer.
        </p>
        <div className="inline-controls">
          <Button
            onClick={() =>
              download(
                "/export?format=csv&ccn=" + ccn + "&state=" + state,
                "caremetrics-measures.csv",
              )
            }
          >
            Download CSV
          </Button>
          <Button
            variant="outline"
            onClick={() =>
              download(
                "/export?format=xlsx&ccn=" + ccn + "&state=" + state,
                "caremetrics-measures.xlsx",
              )
            }
          >
            Download Excel
          </Button>
        </div>
      </div>
    </>
  );
}
