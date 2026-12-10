"use client";

import { useEffect, useRef, useState } from "react";
import type { FormEvent, InputHTMLAttributes } from "react";
import { FileText } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { addInventoryMatch } from "@/lib/api/inventory";
import type { InventoryMatch } from "@/lib/api/inventory";
import { CATEGORY_OPTIONS, FLOORING_OPTIONS } from "@/lib/productCategories";
import { readInventoryMatch } from "./inventoryMatchForm";

function Field({ label, fullWidth, ...props }: InputHTMLAttributes<HTMLInputElement> & { label: string; fullWidth?: boolean }) {
  return (
    <label className={`add-match__field${fullWidth ? " add-match__field--full" : ""}`}>
      <span>{label}{props.required ? " *" : ""}</span>
      <input className="form-control" {...props} />
    </label>
  );
}

export function AddMatch({ reportId }: { reportId: string }) {
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const [kind, setKind] = useState("");
  const [material, setMaterial] = useState("");
  const [vendors, setVendors] = useState([0]);
  const [submitting, setSubmitting] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [submissionError, setSubmissionError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const dialogRef = useRef<HTMLDialogElement>(null);
  const progressRef = useRef<HTMLDivElement>(null);
  const progressInterval = useRef<ReturnType<typeof setInterval> | null>(null);
  const inFlight = useRef(false);
  const nextId = useRef(1);
  const comparisonUrl = success
    ? `/fetch?${new URLSearchParams({ report: reportId, product: success })}`
    : null;

  useEffect(() => {
    if (open) dialogRef.current?.showModal();
  }, [open]);

  useEffect(() => {
    if (comparisonUrl) router.push(comparisonUrl);
  }, [comparisonUrl, router]);

  useEffect(() => {
    if (!submitting) return;
    if (dialogRef.current) dialogRef.current.scrollTop = 0;
    progressRef.current?.focus();
    const warnBeforeLeaving = (event: BeforeUnloadEvent) => {
      event.preventDefault();
      event.returnValue = "";
    };
    window.addEventListener("beforeunload", warnBeforeLeaving);
    return () => window.removeEventListener("beforeunload", warnBeforeLeaving);
  }, [submitting]);

  useEffect(() => {
    if (submissionError) progressRef.current?.focus();
  }, [submissionError]);

  useEffect(() => () => {
    if (progressInterval.current) clearInterval(progressInterval.current);
  }, []);

  const close = () => {
    if (inFlight.current) return;
    setOpen(false);
    setError(null);
    setSubmissionError(null);
    setSuccess(null);
    setKind("");
    setMaterial("");
    setVendors([0]);
  };

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (inFlight.current) return;

    let match: InventoryMatch;
    try {
      match = readInventoryMatch(new FormData(event.currentTarget), vendors);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Please check the form.");
      return;
    }

    inFlight.current = true;
    setProgress(0);
    setSubmitting(true);
    setError(null);
    setSubmissionError(null);
    const increment = 100 / 350;
    progressInterval.current = setInterval(() => {
      setProgress((current) => current + increment >= 90
        ? Math.min(90, current + increment * 0.1)
        : current + increment);
    }, 100);
    try {
      const response = await addInventoryMatch(reportId, match);
      if (response.status === 201 && typeof response.body?.id === "string" && response.body.id) {
        if (progressInterval.current) clearInterval(progressInterval.current);
        progressInterval.current = null;
        setProgress(100);
        await new Promise((resolve) => setTimeout(resolve, 500));
        setSuccess(response.body.id);
      } else {
        const detail = response.error || `Unexpected response (HTTP ${response.status}).`;
        const uncertain = response.status >= 500 || (response.status >= 200 && response.status < 300);
        setSubmissionError(`${detail}${uncertain ? " The outcome may be unknown. Check the inventory before retrying to avoid a duplicate." : ""}`);
      }
    } catch (err) {
      setSubmissionError(`${err instanceof Error ? err.message : "Request failed."} The outcome may be unknown. Check the inventory before retrying to avoid a duplicate.`);
    } finally {
      if (progressInterval.current) clearInterval(progressInterval.current);
      progressInterval.current = null;
      inFlight.current = false;
      setSubmitting(false);
    }
  };

  return (
    <>
      <div className="add-match__trigger">
        <button type="button" className="button button--primary" onClick={() => setOpen(true)}>
          Add Match
        </button>
      </div>
      {open && (
        <dialog ref={dialogRef} className="add-match__dialog"
          aria-labelledby={submitting || submissionError ? "add-match-progress-title" : "add-match-title"}
          onCancel={(event) => { event.preventDefault(); close(); }}>
          {(submitting || submissionError) && (
            <div ref={progressRef} tabIndex={-1} className="report-creation-content">
              <div className="report-creation-icon"><FileText size={48} /></div>
              <h2 id="add-match-progress-title" className="report-creation-title">
                {submissionError ? "Unable to Add to Inventory" : "Adding to Inventory"}
              </h2>
              {submissionError ? (
                <>
                  <p className="add-match__error" role="alert">{submissionError}</p>
                  <button type="button" className="button button--primary" onClick={() => setSubmissionError(null)}>
                    Back to form
                  </button>
                </>
              ) : (
                <>
                  <p className="report-creation-message">We&apos;re adding your match to inventory. This may take a while.</p>
                  <div className="progress-container">
                    <div className="progress-bar" role="progressbar" aria-label="Estimated progress"
                      aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(progress)}>
                      <div className="progress-fill" style={{ width: `${progress}%` }} />
                    </div>
                    <div className="progress-text">{Math.round(progress)}% estimated</div>
                  </div>
                  <p className="report-creation-subtitle">Please don&apos;t close this window or navigate away.</p>
                </>
              )}
            </div>
          )}
          <div hidden={submitting || !!submissionError}>
          <div className="add-match__heading">
            <h2 id="add-match-title">Add Match to Inventory</h2>
            <button type="button" className="add-match__close" onClick={close} disabled={submitting} aria-label="Close">×</button>
          </div>
          {success ? (
            <div className="add-match__success" role="status">
              <p>Match added to inventory. Opening the comparison...</p>
              {comparisonUrl && <Link className="button button--primary" href={comparisonUrl}>View comparison</Link>}
            </div>
          ) : (
            <form onSubmit={submit}>
              <p className="add-match__hint">Fields marked * are required. The report&apos;s reference images will be used.</p>
              <fieldset disabled={submitting} className="add-match__form">
                <section>
                  <h3>Product</h3>
                  <div className="add-match__grid">
                    <Field label="SKU" name="sku" required />
                    <Field label="Brand" name="brand" required />
                    <Field label="Model" name="model" required />
                    <Field label="Series" name="series" />
                    <Field label="Product page URL" name="page" type="url" fullWidth required />
                  </div>
                </section>
                <section>
                  <h3>Characteristics</h3>
                  <div className="add-match__grid">
                    <label className="add-match__field">
                      <span>Type *</span>
                      <select className="form-control select-control" name="kind" required value={kind}
                        onChange={(event) => { setKind(event.target.value); setMaterial(""); }}>
                        <option value="">Select type</option>
                        {FLOORING_OPTIONS.filter((option) => option.value !== "Any").map((option) => (
                          <option key={option.value} value={option.value}>{option.value}</option>
                        ))}
                      </select>
                    </label>
                    <label className="add-match__field">
                      <span>Material *</span>
                      <select className="form-control select-control" name="material" required value={material}
                        onChange={(event) => setMaterial(event.target.value)}>
                        <option value="">Select material</option>
                        {FLOORING_OPTIONS.find((option) => option.value === kind)?.materials.map((option) => (
                          <option key={option} value={option}>{option}</option>
                        ))}
                      </select>
                    </label>
                    {(["look", "texture", "finish", "edge"] as const).map((field) => (
                      <label className="add-match__field" key={field}>
                        <span>{field[0].toUpperCase() + field.slice(1)}</span>
                        <select className="form-control select-control" name={field} defaultValue="">
                          <option value="">Any</option>
                          {CATEGORY_OPTIONS[field].map((option) => (
                            <option key={option.value} value={option.value}>{option.label}</option>
                          ))}
                        </select>
                      </label>
                    ))}
                  </div>
                </section>
                <section>
                  <h3>Format</h3>
                  <div className="add-match__grid">
                    <Field label="Length (inches)" name="length" type="number" min="0" step="any" required />
                    <Field label="Width (inches)" name="width" type="number" min="0" step="any" required />
                    <Field label="Depth (mm)" name="thickness" type="number" min="0" step="any" />
                  </div>
                </section>
                <section>
                  <h3>Vendors</h3>
                  {vendors.map((id, index) => (
                    <div className="add-match__group" key={id}>
                      <div className="add-match__group-heading">
                        <h4>Vendor {index + 1}</h4>
                        {index > 0 && <button type="button" onClick={() => setVendors(vendors.filter((item) => item !== id))}>Remove</button>}
                      </div>
                      {index === 0 && <p className="add-match__hint">The first vendor uses the product SKU.</p>}
                      <div className="add-match__grid">
                        {index > 0 && <Field label="Vendor SKU" name={`vendor-sku-${id}`} required />}
                        <Field label="Store" name={`store-${id}`} required />
                        <Field label="Name" name={`name-${id}`} required />
                        <Field label="Vendor page URL" name={`vendor-page-${id}`} type="url" fullWidth required />
                        <label className="add-match__field">
                          <span>Price</span>
                          <span className="add-match__price">
                            <span aria-hidden="true">$</span>
                            <input className="form-control" name={`price-${id}`} type="text" inputMode="decimal"
                              pattern="([0-9]+(\.[0-9]{1,2})?|\.[0-9]{1,2})" aria-label="Price in dollars" />
                          </span>
                        </label>
                        <label className="add-match__checkbox">
                          <input type="checkbox" name={`discontinued-${id}`} />
                          <span>Discontinued</span>
                        </label>
                      </div>
                    </div>
                  ))}
                  <button type="button" className="add-match__add" onClick={() => setVendors([...vendors, nextId.current++])}>+ Add vendor</button>
                </section>
              </fieldset>
              {error && <p className="add-match__error" role="alert">{error}</p>}
              <div className="add-match__actions">
                <button type="button" className="button button--secondary" onClick={close} disabled={submitting}>Cancel</button>
                <button type="submit" className="button button--primary" disabled={submitting}>
                  {submitting ? "Adding match..." : "Add to inventory"}
                </button>
              </div>
            </form>
          )}
          </div>
        </dialog>
      )}
    </>
  );
}
