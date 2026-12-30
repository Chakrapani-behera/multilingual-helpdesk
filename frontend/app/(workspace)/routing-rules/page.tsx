"use client";

import { useCallback, useEffect, useState } from "react";

import { apiRequest } from "@/lib/api";

import type {
  RoutingRule,
  RoutingRuleCreate,
  QueueSummary,
} from "@/types/routing";

import RoutingRuleTable from "@/components/routing-rules/RoutingRuleTable";
import RoutingRuleForm from "@/components/routing-rules/RoutingRuleForm";

export default function RoutingRulesPage() {
  const [rules, setRules] = useState<RoutingRule[]>([]);
  const [editingRule, setEditingRule] = useState<RoutingRule | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [queues, setQueues] = useState<QueueSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchQueues = async () => {
    try {
      const data = await apiRequest<QueueSummary[]>("/api/queues/");
      setQueues(data);
    } catch (error) {
      console.error("Failed to fetch queues:", error);
    }
  };

  // Fetch all routing rules.
  const fetchRules = useCallback(async () => {
    try {
      setError("");

      const data = await apiRequest<RoutingRule[]>("/api/routing-rules/");

      setRules(data);
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Failed to load routing rules."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchRules();
    fetchQueues();
  }, [fetchRules]);

  // Create or update a routing rule.
  async function handleSubmit(data: RoutingRuleCreate) {
    if (editingRule) {
      await apiRequest<RoutingRule>(
        `/api/routing-rules/${editingRule.id}`,
        {
          method: "PUT",
          body: JSON.stringify(data),
        }
      );
    } else {
      await apiRequest<RoutingRule>("/api/routing-rules/", {
        method: "POST",
        body: JSON.stringify(data),
      });
    }

    setShowForm(false);
    setEditingRule(null);

    await fetchRules();
  }

  // Enable or disable a routing rule.
  async function handleToggleStatus(rule: RoutingRule) {
    try {
      await apiRequest<RoutingRule>(
        `/api/routing-rules/${rule.id}/status`,
        {
          method: "PATCH",
          body: JSON.stringify({
            is_active: !rule.is_active,
          }),
        }
      );

      await fetchRules();
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Failed to update rule status."
      );
    }
  }

  // Delete a routing rule.
  async function handleDelete(rule: RoutingRule) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${rule.name}"?`
    );

    if (!confirmed) return;

    try {
      await apiRequest<void>(`/api/routing-rules/${rule.id}`, {
        method: "DELETE",
      });

      await fetchRules();
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Failed to delete routing rule."
      );
    }
  }

  // Open the form in create mode.
  function handleCreate() {
    setEditingRule(null);
    setShowForm(true);
  }

  // Open the form in edit mode.
  function handleEdit(rule: RoutingRule) {
    setEditingRule(rule);
    setShowForm(true);
  }

  function handleCancel() {
    setShowForm(false);
    setEditingRule(null);
  }

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center px-4">
        <div className="flex flex-col items-center gap-3">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-200 border-t-blue-600" />
          <p className="text-sm text-slate-600">
            Loading routing rules...
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-100 px-3 py-5 text-slate-900 sm:px-6 sm:py-8">
      <div className="mx-auto w-full max-w-7xl space-y-5 sm:space-y-6">

        {/* Page header */}
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="min-w-0">
            <h1 className="text-2xl font-bold text-slate-900 sm:text-3xl">
              Routing Rules
            </h1>

            <p className="mt-1 text-sm text-slate-600 sm:text-base">
              Configure automatic ticket assignment rules.
            </p>
          </div>

          {!showForm && (
            <button
              onClick={handleCreate}
              className="inline-flex w-full items-center justify-center rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 sm:w-auto"
            >
              + Create Rule
            </button>
          )}
        </div>

        {/* Error message */}
        {error && (
          <div
            role="alert"
            className="flex flex-col gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700 sm:flex-row sm:items-center sm:justify-between sm:gap-4"
          >
            <span className="min-w-0 wrap-break-word">{error}</span>

            <button
              onClick={() => setError("")}
              className="self-start font-semibold hover:text-red-900 sm:self-auto"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Create/Edit form */}
        {showForm ? (
          <div className="min-w-0 rounded-xl">
            <RoutingRuleForm
              key={editingRule?.id ?? "new"}
              initialRule={editingRule}
              queues={queues}
              onSubmit={handleSubmit}
              onCancel={handleCancel}
            />
          </div>
        ) : (
          /* Routing rules table */
          <div className="min-w-0 overflow-hidden rounded-xl">
            <RoutingRuleTable
              rules={rules}
              onEdit={handleEdit}
              onToggleStatus={handleToggleStatus}
              onDelete={handleDelete}
            />
          </div>
        )}
      </div>
    </div>
  );
}