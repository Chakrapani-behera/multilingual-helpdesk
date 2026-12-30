"use client";

import type { RoutingRule } from "@/types/routing";

interface RoutingRuleTableProps {
  rules: RoutingRule[];
  onEdit: (rule: RoutingRule) => void;
  onToggleStatus: (rule: RoutingRule) => void;
  onDelete: (rule: RoutingRule) => void;
}

export default function RoutingRuleTable({
  rules,
  onEdit,
  onToggleStatus,
  onDelete,
}: RoutingRuleTableProps) {
  return (
    <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
      <table className="w-full text-left text-sm text-slate-700">
        <thead className="bg-slate-50 text-slate-600">
          <tr>
            <th className="px-5 py-4 font-semibold">Priority</th>
            <th className="px-5 py-4 font-semibold">Rule Name</th>
            <th className="px-5 py-4 font-semibold">Condition Type</th>
            <th className="px-5 py-4 font-semibold">Conditions</th>
            <th className="px-5 py-4 font-semibold">Queue</th>
            <th className="px-5 py-4 font-semibold">Urgency</th>
            <th className="px-5 py-4 font-semibold">Status</th>
            <th className="px-5 py-4 font-semibold">Actions</th>
          </tr>
        </thead>

        <tbody className="divide-y divide-slate-100 bg-white">
          {rules.length === 0 ? (
            <tr>
              <td
                colSpan={8}
                className="px-5 py-10 text-center text-slate-500"
              >
                No routing rules found.
              </td>
            </tr>
          ) : (
            rules.map((rule) => (
              <tr
                key={rule.id}
                className="transition-colors hover:bg-slate-50"
              >
                <td className="px-5 py-4 text-slate-700">
                  {rule.rule_order}
                </td>

                <td className="px-5 py-4 font-medium text-slate-900">
                  {rule.name}
                </td>

                <td className="px-5 py-4 capitalize text-slate-700">
                  {rule.condition_type}
                </td>

                <td className="px-5 py-4">
                  <pre className="whitespace-pre-wrap text-xs text-slate-700">
                    {JSON.stringify(rule.conditions, null, 2)}
                  </pre>
                </td>

                <td className="px-5 py-4 text-slate-700">
                  {rule.queue.name}
                </td>

                <td className="px-5 py-4 capitalize text-slate-700">
                  {rule.set_urgency ?? "Unchanged"}
                </td>

                <td className="px-5 py-4">
                  <span
                    className={`inline-flex rounded-full px-3 py-1 text-xs font-medium ${
                      rule.is_active
                        ? "bg-green-100 text-green-700"
                        : "bg-gray-100 text-gray-600"
                    }`}
                  >
                    {rule.is_active ? "Active" : "Inactive"}
                  </span>
                </td>

                <td className="px-5 py-4">
                  <div className="flex items-center gap-3 whitespace-nowrap">
                    <button
                      type="button"
                      onClick={() => onEdit(rule)}
                      className="font-medium text-blue-600 hover:text-blue-800"
                    >
                      Edit
                    </button>

                    <button
                      type="button"
                      onClick={() => onToggleStatus(rule)}
                      className={`font-medium ${
                        rule.is_active
                          ? "text-amber-600 hover:text-amber-800"
                          : "text-green-600 hover:text-green-800"
                      }`}
                    >
                      {rule.is_active ? "Disable" : "Enable"}
                    </button>

                    <button
                      type="button"
                      onClick={() => onDelete(rule)}
                      className="font-medium text-red-600 hover:text-red-800"
                    >
                      Delete
                    </button>
                  </div>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}