
"use client";

import { useState } from "react";

import { apiRequest } from "@/lib/api";

import type { TicketDetail, Queue } from "@/types/ticket";

import type {
  TicketReview,
  TicketReviewResponse,
} from "@/types/review";

interface ClassificationReviewProps {
  ticket: TicketDetail;
  queues: Queue[];
  hasReviewed: boolean;
  onReviewed: () => void;
}

const inputClass =
  "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus:border-blue-500 focus:outline-none";

const labelClass =
  "mb-1 block text-sm font-medium text-slate-700";

export default function ClassificationReview({
  ticket,
  queues,
  hasReviewed,
  onReviewed,
}: ClassificationReviewProps) {
  const [showCorrectionForm, setShowCorrectionForm] = useState(false);

  const [language, setLanguage] = useState("");
  const [script, setScript] = useState("");
  const [category, setCategory] = useState("");
  const [urgency, setUrgency] = useState("");
  const [queueId, setQueueId] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function submitReview(data: TicketReview) {
    try {
      setSubmitting(true);
      setError("");
      setSuccess("");

      const response = await apiRequest<TicketReviewResponse>(
        `/api/tickets/${ticket.id}/review`,
        {
          method: "PATCH",
          body: JSON.stringify(data),
        }
      );

      setSuccess(response.message);
      setShowCorrectionForm(false);
      onReviewed();
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Failed to save ticket review."
      );
    } finally {
      setSubmitting(false);
    }
  }

  function handleConfirm() {
    const confirmed = window.confirm(
      "Are you sure the AI classification is correct?"
    );

    if (!confirmed) return;

    submitReview({
      action: "confirm",
    });
  }

  function handleCorrection(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const corrections: TicketReview = {
      action: "correct",
    };

    if (language) corrections.corrected_language =
      language as TicketReview["corrected_language"];

    if (script) corrections.corrected_script =
      script as TicketReview["corrected_script"];

    if (category) corrections.corrected_category =
      category as TicketReview["corrected_category"];

    if (urgency) corrections.corrected_urgency =
      urgency as TicketReview["corrected_urgency"];

    if (queueId) corrections.corrected_queue_id = Number(queueId);

    const hasCorrection =
      language || script || category || urgency || queueId;

    if (!hasCorrection) {
      setError("Please change at least one field.");
      return;
    }

    submitReview(corrections);
  }


  if (ticket.classification_status !== "completed" || hasReviewed) {
    return null;
  }

  return (
    
    <section className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">

      {/* Header */}
      <div>
        <h2 className="text-lg font-semibold text-slate-900">
          AI Classification Review
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          Review the AI predictions and confirm or correct them.
        </p>
      </div>

      {/* AI predictions */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">

        <PredictionCard
          label="Language"
          value={ticket.language}
        />

        <PredictionCard
          label="Script"
          value={ticket.script}
        />

        <PredictionCard
          label="Category"
          value={ticket.category}
        />

        <PredictionCard
          label="Urgency"
          value={ticket.urgency}
        />

        <PredictionCard
          label="Queue"
          value={ticket.queue?.name ?? "Unknown"}
        />

      </div>

      {/* Error and success messages */}
      {error && (
        <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {success && (
        <div className="rounded-lg bg-green-50 p-3 text-sm text-green-700">
          {success}
        </div>
      )}

      {/* Action buttons */}
      {!showCorrectionForm && (
        <div className="flex flex-wrap gap-3 border-t border-slate-100 pt-4">

          <button
            onClick={handleConfirm}
            disabled={submitting}
            className="rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50"
          >
            Confirm AI Prediction
          </button>

          <button
            onClick={() => {
              setError("");
              setSuccess("");
              setShowCorrectionForm(true);
            }}
            disabled={submitting}
            className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            Correct Classification
          </button>

        </div>
      )}

      {/* Correction form */}
      {showCorrectionForm && (
        <form
          onSubmit={handleCorrection}
          className="space-y-4 border-t border-slate-100 pt-4"
        >

          <h3 className="font-semibold text-slate-900">
            Correct AI Classification
          </h3>

          <p className="text-sm text-slate-500">
            Only select fields that need correction. Leave other fields
            unchanged.
          </p>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

            {/* Language */}
            <div>
              <label className={labelClass}>
                Correct Language
              </label>

              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className={inputClass}
              >
                <option value="">Keep current prediction</option>
                <option value="english">English</option>
                <option value="hindi">Hindi</option>
                <option value="bangla">Bangla</option>
              </select>
            </div>

            {/* Script */}
            <div>
              <label className={labelClass}>
                Correct Script
              </label>

              <select
                value={script}
                onChange={(e) => setScript(e.target.value)}
                className={inputClass}
              >
                <option value="">Keep current prediction</option>
                <option value="latin">Latin</option>
                <option value="devanagari">Devanagari</option>
                <option value="bengali">Bengali</option>
              </select>
            </div>

            {/* Category */}
            <div>
              <label className={labelClass}>
                Correct Category
              </label>

              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className={inputClass}
              >
                <option value="">Keep current prediction</option>
                <option value="security">Security</option>
                <option value="billing">Billing</option>
                <option value="account">Account</option>
                <option value="technical">Technical</option>
                <option value="other">Other</option>
              </select>
            </div>

            {/* Urgency */}
            <div>
              <label className={labelClass}>
                Correct Urgency
              </label>

              <select
                value={urgency}
                onChange={(e) => setUrgency(e.target.value)}
                className={inputClass}
              >
                <option value="">Keep current prediction</option>
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </div>

            {/* Queue */}
            <div className="sm:col-span-2">
              <label className={labelClass}>
                Correct Queue
              </label>

              <select
                value={queueId}
                onChange={(e) => setQueueId(e.target.value)}
                className={inputClass}
              >
  

                {queues.map((queue) => (
                  <option key={queue.id} value={queue.id}>
                    {queue.name}
                  </option>
                ))}
              </select>
            </div>

          </div>

          {/* Form actions */}
          <div className="flex justify-end gap-3 border-t border-slate-100 pt-4">

            <button
              type="button"
              onClick={() => {
                setShowCorrectionForm(false);
                setError("");
              }}
              disabled={submitting}
              className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Cancel
            </button>

            <button
              type="submit"
              disabled={submitting}
              className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
            >
              {submitting ? "Saving..." : "Save Corrections"}
            </button>

          </div>

        </form>
      )}

    </section>
  );
}

function PredictionCard({
  label,
  value,
}: {
  label: string;
  value: string | null | undefined;
}) {
  return (
    <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
        {label}
      </p>

      <p className="mt-2 text-sm font-semibold capitalize text-slate-900">
        {value ?? "Unknown"}
      </p>
    </div>
  );
}
