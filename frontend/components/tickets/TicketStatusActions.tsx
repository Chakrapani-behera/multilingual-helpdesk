"use client";

import { useState } from "react";
import { apiRequest } from "@/lib/api";

interface TicketStatusActionsProps {
  ticketId: number;
  currentStatus: string;
  onStatusUpdated: () => void;
}

const statusTransitions: Record<string, string[]> = {
  open: ["in_progress"],
  in_progress: ["resolved", "closed"],
  resolved: ["in_progress", "closed"],
  closed: [],
};

export default function TicketStatusActions({
  ticketId,
  currentStatus,
  onStatusUpdated,
}: TicketStatusActionsProps) {
  const [updating, setUpdating] = useState(false);
  const [error, setError] = useState("");

  const availableStatuses = statusTransitions[currentStatus] || [];

  async function handleStatusChange(newStatus: string) {
    setUpdating(true);
    setError("");

    try {
      await apiRequest(`/api/tickets/${ticketId}/status`, {
        method: "PATCH",
        body: JSON.stringify({
          status: newStatus,
        }),
      });

      onStatusUpdated();
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to update ticket status."
      );
    } finally {
      setUpdating(false);
    }
  }

  return (
    <div className="rounded-lg border border-gray-200 bg-white p-5">
      <h2 className="mb-3 text-lg font-semibold text-gray-800">
        Update Ticket Status
      </h2>

      {availableStatuses.length === 0 ? (
        <p className="text-sm text-gray-500">
          No further status changes are available.
        </p>
      ) : (
        <div className="flex flex-wrap gap-3">
          {availableStatuses.map((status) => (
            <button
              key={status}
              onClick={() => handleStatusChange(status)}
              disabled={updating}
              className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {updating
                ? "Updating..."
                : `Mark as ${status.replace("_", " ")}`}
            </button>
          ))}
        </div>
      )}

      {error && (
        <p className="mt-3 text-sm text-red-600">{error}</p>
      )}
    </div>
  );
}