"use client";

import { useEffect, useState, type FormEvent } from "react";

import type {
  RoutingRule,
  RoutingRuleCreate,
  ConditionType,
  QueueSummary,
} from "@/types/routing";

interface RoutingRuleFormProps {
  initialRule: RoutingRule | null;
  queues: QueueSummary[];
  onSubmit: (data: RoutingRuleCreate) => Promise<void>;
  onCancel: () => void;
}

const categories = ["security", "billing", "account", "technical", "other"];
const urgencies = ["low", "medium", "high"];
const languages = ["english", "hindi", "bangla"];
const scripts = ["latin", "devanagari", "bengali"];

const inputClass =
  "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100";

const labelClass =
  "mb-1 block text-sm font-medium text-slate-700";

export default function RoutingRuleForm({
  initialRule,
  queues,
  onSubmit,
  onCancel,
}: RoutingRuleFormProps) {
  const [name, setName] = useState("");
  const [ruleOrder, setRuleOrder] = useState("1");
  const [conditionType, setConditionType] =
  useState<ConditionType>("category");
  const [queueId, setQueueId] = useState("");

  // Urgency to apply when the rule matches.
  const [setUrgency, setSetUrgency] = useState("");

  // Conditions used to match tickets.
  const [category, setCategory] = useState("");
  const [min, setMin] = useState("");
  const [max, setMax] = useState("");
  const [conditionUrgency, setConditionUrgency] = useState("");
  const [language, setLanguage] = useState("");
  const [script, setScript] = useState("");
  const [confidenceMin, setConfidenceMin] = useState("");
  const [confidenceMax, setConfidenceMax] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState("");

  // Populate or reset the form.
  useEffect(() => {
    setFormError("");

    if (!initialRule) {
      setName("");
      setRuleOrder("1");
      setConditionType("category");
      setQueueId("");
      setSetUrgency("");
      setCategory("");
      setMin("");
      setMax("");
      setConditionUrgency("");
      setLanguage("");
      setScript("");
      setConfidenceMin("");
      setConfidenceMax("");
      return;
    }

    const conditions = initialRule.conditions;

    setName(initialRule.name);
    setRuleOrder(String(initialRule.rule_order));
    setConditionType(initialRule.condition_type);
    setQueueId(String(initialRule.queue_id));
    setSetUrgency(initialRule.set_urgency ?? "");

    setCategory(String(conditions.category ?? ""));
    setMin(String(conditions.min ?? ""));
    setMax(String(conditions.max ?? ""));

    setConditionUrgency(String(conditions.urgency ?? ""));
    setLanguage(String(conditions.language ?? ""));
    setScript(String(conditions.script ?? ""));
    setConfidenceMin(String(conditions.confidence_min ?? ""));
    setConfidenceMax(String(conditions.confidence_max ?? ""));
  }, [initialRule]);

  function addConfidenceConditions(
    conditions: Record<string, string | number>,
    minimum: string,
    maximum: string,
    minKey: string,
    maxKey: string
  ) {
    const minValue =
      minimum.trim() === "" ? null : Number(minimum);

    const maxValue =
      maximum.trim() === "" ? null : Number(maximum);

    if (
      minValue !== null &&
      (!Number.isFinite(minValue) || minValue < 0 || minValue > 1)
    ) {
      throw new Error(
        "Minimum confidence must be between 0 and 1."
      );
    }

    if (
      maxValue !== null &&
      (!Number.isFinite(maxValue) || maxValue < 0 || maxValue > 1)
    ) {
      throw new Error(
        "Maximum confidence must be between 0 and 1."
      );
    }

    if (
      minValue !== null &&
      maxValue !== null &&
      minValue > maxValue
    ) {
      throw new Error(
        "Minimum confidence cannot exceed maximum confidence."
      );
    }

    if (minValue !== null) {
      conditions[minKey] = minValue;
    }

    if (maxValue !== null) {
      conditions[maxKey] = maxValue;
    }
  }

  function buildConditions(): Record<string, string | number> {
    const conditions: Record<string, string | number> = {};

    if (conditionType === "category") {
      if (!category) {
        throw new Error("Please select a category.");
      }

      conditions.category = category;
    }

    if (conditionType === "confidence") {
      addConfidenceConditions(
        conditions,
        min,
        max,
        "min",
        "max"
      );

      if (Object.keys(conditions).length === 0) {
        throw new Error(
          "Enter at least a minimum or maximum confidence."
        );
      }
    }

    if (conditionType === "all") {
      if (category) {
        conditions.category = category;
      }

      if (conditionUrgency) {
        conditions.urgency = conditionUrgency;
      }

      if (language) {
        conditions.language = language;
      }

      if (script) {
        conditions.script = script;
      }

      addConfidenceConditions(
        conditions,
        confidenceMin,
        confidenceMax,
        "confidence_min",
        "confidence_max"
      );

      if (Object.keys(conditions).length === 0) {
        throw new Error(
          "Provide at least one combined condition."
        );
      }
    }

    return conditions;
  }

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();
    setFormError("");

    try {
      const conditions = buildConditions();

      // Validate rule name.
      if (name.trim().length < 3) {
        throw new Error(
          "Rule name must contain at least 3 characters."
        );
      }

      // Validate priority.
      const priority = Number(ruleOrder);

      if (!Number.isInteger(priority) || priority <= 0) {
        throw new Error(
          "Priority must be a positive integer."
        );
      }

      // Validate queue selection.
      const selectedQueueId = Number(queueId);

      if (
        !queueId ||
        !Number.isInteger(selectedQueueId) ||
        selectedQueueId <= 0 ||
        !queues.some((queue) => queue.id === selectedQueueId)
      ) {
        throw new Error("Please select a valid queue.");
      }

      const data: RoutingRuleCreate = {
        name: name.trim(),
        rule_order: priority,
        condition_type: conditionType,
        conditions,
        queue_id: selectedQueueId,
        set_urgency: setUrgency
          ? (setUrgency as "low" | "medium" | "high")
          : null,
      };

      setSubmitting(true);

      await onSubmit(data);
    } catch (error) {
      setFormError(
        error instanceof Error
          ? error.message
          : "Something went wrong."
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 text-slate-900 shadow-sm"
    >
      <h2 className="text-lg font-semibold text-gray-900">
        {initialRule ? "Edit Routing Rule" : "Create Routing Rule"}
      </h2>

      {formError && (
        <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {formError}
        </div>
      )}

      {/* Basic rule details */}
      <div>
        <label className={labelClass}>Rule Name</label>

        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          minLength={3}
          maxLength={100}
          required
          className={inputClass}
          placeholder="Example: Security Tickets"
        />
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <label className={labelClass}>Priority</label>

          <input
            type="number"
            min="1"
            step="1"
            value={ruleOrder}
            onChange={(e) => setRuleOrder(e.target.value)}
            required
            className={inputClass}
          />
        </div>

        <div>
          <label className={labelClass}>Condition Type</label>

          <select
            value={conditionType}
            onChange={(e) =>
              setConditionType(e.target.value as ConditionType)
            }
            className={inputClass}
          >
            <option value="category">Category</option>
            <option value="confidence">Confidence</option>
            <option value="all">All Conditions</option>
          </select>
        </div>
      </div>

      {/* Category condition */}
      {conditionType === "category" && (
        <div>
          <label className={labelClass}>Category</label>

          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            required
            className={inputClass}
          >
            <option value="">Select category</option>

            {categories.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Confidence condition */}
      {conditionType === "confidence" && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className={labelClass}>
              Minimum Confidence
            </label>

            <input
              type="number"
              min="0"
              max="1"
              step="0.01"
              value={min}
              onChange={(e) => setMin(e.target.value)}
              className={inputClass}
              placeholder="Example: 0.5"
            />
          </div>

          <div>
            <label className={labelClass}>
              Maximum Confidence
            </label>

            <input
              type="number"
              min="0"
              max="1"
              step="0.01"
              value={max}
              onChange={(e) => setMax(e.target.value)}
              className={inputClass}
              placeholder="Example: 0.8"
            />
          </div>
        </div>
      )}

      {/* Combined conditions */}
      {conditionType === "all" && (
        <div className="space-y-4 rounded-lg bg-slate-50 p-4">
          <p className="text-sm font-medium text-slate-700">
            Add one or more conditions. Leave unused fields empty.
          </p>

          <div>
            <label className={labelClass}>Category</label>

            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className={inputClass}
            >
              <option value="">Any category</option>

              {categories.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div>
              <label className={labelClass}>Urgency</label>

              <select
                value={conditionUrgency}
                onChange={(e) =>
                  setConditionUrgency(e.target.value)
                }
                className={inputClass}
              >
                <option value="">Any urgency</option>

                {urgencies.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className={labelClass}>Language</label>

              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className={inputClass}
              >
                <option value="">Any language</option>

                {languages.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className={labelClass}>Script</label>

              <select
                value={script}
                onChange={(e) => setScript(e.target.value)}
                className={inputClass}
              >
                <option value="">Any script</option>

                {scripts.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className={labelClass}>
                Minimum Confidence
              </label>

              <input
                type="number"
                min="0"
                max="1"
                step="0.01"
                value={confidenceMin}
                onChange={(e) =>
                  setConfidenceMin(e.target.value)
                }
                className={inputClass}
                placeholder="Example: 0.5"
              />
            </div>

            <div>
              <label className={labelClass}>
                Maximum Confidence
              </label>

              <input
                type="number"
                min="0"
                max="1"
                step="0.01"
                value={confidenceMax}
                onChange={(e) =>
                  setConfidenceMax(e.target.value)
                }
                className={inputClass}
                placeholder="Example: 0.8"
              />
            </div>
          </div>
        </div>
      )}

      {/* Routing destination and urgency action */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <label className={labelClass}>Assign Queue</label>

          <select
            value={queueId}
            onChange={(e) => setQueueId(e.target.value)}
            required
            className={inputClass}
          >
            <option value="">Select queue</option>

            {queues.map((queue) => (
              <option key={queue.id} value={queue.id}>
                {queue.name}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className={labelClass}>Set Urgency</label>

          <select
            value={setUrgency}
            onChange={(e) => setSetUrgency(e.target.value)}
            className={inputClass}
          >
            <option value="">Do not change urgency</option>

            {urgencies.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Actions */}
      <div className="flex justify-end gap-3 border-t border-gray-200 pt-4">
        <button
          type="button"
          onClick={onCancel}
          disabled={submitting}
          className="rounded-lg border border-gray-300 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
        >
          Cancel
        </button>

        <button
          type="submit"
          disabled={submitting || queues.length === 0}
          className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {submitting
            ? "Saving..."
            : initialRule
              ? "Update Rule"
              : "Create Rule"}
        </button>
      </div>
    </form>
  );
}