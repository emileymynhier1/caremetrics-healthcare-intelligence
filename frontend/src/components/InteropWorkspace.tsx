import {
  Activity,
  CheckCircle2,
  AlertCircle,
  ChevronRight,
} from "lucide-react";
import { Button } from "./ui/button";
import { Empty } from "./Empty";
import type { FhirResult } from "../api";
type Props = {
  role: string;
  fhir: string;
  setFhir: (v: string) => void;
  fhirResult: FhirResult | null;
  validate: () => Promise<void>;
  reset: () => Promise<void>;
};
export function InteropWorkspace({
  role,
  fhir,
  setFhir,
  fhirResult,
  validate,
  reset,
}: Props) {
  return (
    <>
      <div className="alert">
        <Activity size={20} />
        <span>
          SYNTHETIC DATA ONLY · Scoped FHIR R4 structure and reference checks.
          No EHR connection, Epic integration or certification.
        </span>
      </div>
      <div className="two-col">
        <div className="panel">
          <h2>Resource ingestion</h2>
          <p>
            Patient, Encounter, Observation, Measure and MeasureReport in an
            isolated collection bundle.
          </p>
          <label htmlFor="fhir">Synthetic bundle JSON</label>
          <textarea
            id="fhir"
            className="code-editor"
            spellCheck={false}
            value={fhir}
            onChange={(e) => setFhir(e.target.value)}
          />
          <div className="inline-controls">
            <Button disabled={role === "executive"} onClick={() => validate()}>
              Validate and map
            </Button>
            <Button variant="outline" onClick={() => reset()}>
              Reset sample
            </Button>
          </div>
        </div>
        <div className="panel">
          <h2>Validation and transformation</h2>
          {fhirResult ? (
            <>
              <div className={"alert " + (fhirResult.valid ? "" : "error")}>
                {fhirResult.valid ? (
                  <CheckCircle2 size={20} />
                ) : (
                  <AlertCircle size={20} />
                )}
                <b>
                  {fhirResult.valid
                    ? "Scoped checks passed"
                    : "Validation failed"}
                </b>
              </div>
              {fhirResult.errors.map((e: string, i: number) => (
                <p key={i} className="error-text">
                  {e}
                </p>
              ))}
              {fhirResult.mapped.map((r: FhirResult["mapped"][number]) => (
                <div className="mapping" key={r.synthetic_id}>
                  <b>{r.resource_type}</b>
                  <ChevronRight size={16} />
                  <span>{r.mapped_entity}</span>
                  <small>{r.synthetic_id}</small>
                </div>
              ))}
              <p className="method-note">{fhirResult.limitation}</p>
            </>
          ) : (
            <Empty
              title="Ready to validate"
              text="Run the sample, then remove a required field or break a reference to inspect the error path."
            />
          )}
        </div>
      </div>
    </>
  );
}
