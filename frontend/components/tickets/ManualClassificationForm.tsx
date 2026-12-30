"use client";

import { useState, type FormEvent } from "react";
import { apiRequest } from "@/lib/api";

type Language = "english" | "hindi" | "bangla";
type Script = "latin" | "devanagari" | "bengali";
type Category = "security" | "billing" | "account" | "technical" | "other";
type Urgency = "low" | "medium" | "high";

interface ManualClassificationFormProps {
  ticketId: number;
  onClassificationUpdated: () => void;
}

export default function ManualClassificationForm({
  ticketId,
  onClassificationUpdated,
}: ManualClassificationFormProps) {
  const [language, setLanguage] = useState<Language>("english");
  const [script, setScript] = useState<Script>("latin");
  const [category, setCategory] = useState<Category>("other");
  const [urgency, setUrgency] = useState<Urgency>("medium");
  const [queueId, setQueueId] = useState("automatic");

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();

    if (submitting) return;

    setSubmitting(true);
    setError("");
    setSuccess("");

    try {
      const payload = {
        language,
        script,
        category,
        urgency,
        queue_id:
          queueId === "automatic" ? null : Number(queueId),
      };

      await apiRequest(
        `/api/tickets/${ticketId}/manual-classification`,
        {
          method: "PATCH",
          body: JSON.stringify(payload),
        }
      );

      setSuccess("Ticket classified successfully.");

      onClassificationUpdated();
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to classify ticket."
      );
    } finally {
      setSubmitting(false);
    }
  }

  const selectClass =
    "w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500";

  const labelClass =
    "mb-1 block text-sm font-medium text-gray-700";

  return (
    <section className="rounded-lg border border-gray-200 bg-white p-6 shadow-sm">
      <h2 className="text-lg font-semibold text-gray-900">
        Manual Classification
      </h2>

      <p className="mt-1 text-sm text-gray-500">
        AI classification is pending or failed. Enter the correct
        classification details manually.
      </p>

      <form onSubmit={handleSubmit} className="mt-5 space-y-4">

        {/* Language */}
        <div>
          <label htmlFor="language" className={labelClass}>
            Language
          </label>

          <select
            id="language"
            value={language}
            onChange={(e) =>
              setLanguage(e.target.value as Language)
            }
            className={selectClass}
          >
            <option value="english">English</option>
            <option value="hindi">Hindi</option>
            <option value="bangla">Bangla</option>
          </select>
        </div>

        {/* Script */}
        <div>
          <label htmlFor="script" className={labelClass}>
            Script
          </label>

          <select
            id="script"
            value={script}
            onChange={(e) =>
              setScript(e.target.value as Script)
            }
            className={selectClass}
          >
            <option value="latin">Latin</option>
            <option value="devanagari">Devanagari</option>
            <option value="bengali">Bengali</option>
          </select>
        </div>

        {/* Category */}
        <div>
          <label htmlFor="category" className={labelClass}>
            Category
          </label>

          <select
            id="category"
            value={category}
            onChange={(e) =>
              setCategory(e.target.value as Category)
            }
            className={selectClass}
          >
            <option value="security">Security</option>
            <option value="billing">Billing</option>
            <option value="account">Account</option>
            <option value="technical">Technical</option>
            <option value="other">Other</option>
          </select>
        </div>

        {/* Urgency */}
        <div>
          <label htmlFor="urgency" className={labelClass}>
            Urgency
          </label>

          <select
            id="urgency"
            value={urgency}
            onChange={(e) =>
              setUrgency(e.target.value as Urgency)
            }
            className={selectClass}
          >
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>
        </div>

        {/* Queue */}
        <div>
          <label htmlFor="queue" className={labelClass}>
            Assign Queue
          </label>

          <select
            id="queue"
            value={queueId}
            onChange={(e) => setQueueId(e.target.value)}
            className={selectClass}
          >
            <option value="automatic">Automatic routing</option>
            <option value="1">Security</option>
            <option value="2">Technical</option>
            <option value="3">Billing</option>
            <option value="4">Account</option>
            <option value="5">General</option>
            <option value="6">Triage</option>
          </select>
        </div>

        {error && (
          <p className="rounded-md bg-red-50 p-3 text-sm text-red-700">
            {error}
          </p>
        )}

        {success && (
          <p className="rounded-md bg-green-50 p-3 text-sm text-green-700">
            {success}
          </p>
        )}

        <button
          type="submit"
          disabled={submitting}
          className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {submitting
            ? "Classifying..."
            : "Submit Classification"}
        </button>
      </form>
    </section>
  );
}