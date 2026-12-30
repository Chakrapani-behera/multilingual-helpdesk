"use client";

import { useEffect, useState } from "react";

import { apiRequest } from "@/lib/api";
import type { Ticket } from "@/types/ticket";

import TicketFilters from "@/components/tickets/TicketFilters";
import TicketTable from "@/components/tickets/TicketTable";
import TicketPagination from "@/components/tickets/TicketPagination";

const PAGE_SIZE = 20;

export default function TicketsPage() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [status, setStatus] = useState("all");
  const [queueId, setQueueId] = useState("all");
  const [classificationStatus, setClassificationStatus] = useState("all");
  const [skip, setSkip] = useState(0);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadTickets() {
      setLoading(true);
      setError("");

      try {
        const params = new URLSearchParams({
          skip: String(skip),
          limit: String(PAGE_SIZE),
        });

        if (status !== "all") {
          params.set("ticket_status", status);
        }

        if (queueId !== "all") {
          params.set("queue_id", queueId);
        }

        if (classificationStatus !== "all") {
          params.set("classification_status", classificationStatus);
        }

        const data = await apiRequest<Ticket[]>(
          `/api/tickets/?${params.toString()}`
        );

        setTickets(data);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load tickets."
        );
      } finally {
        setLoading(false);
      }
    }

    loadTickets();
  }, [status, queueId, classificationStatus, skip]);

  function handleStatusChange(newStatus: string) {
    setStatus(newStatus);
    setSkip(0);
  }

  function handleQueueChange(newQueueId: string) {
    setQueueId(newQueueId);
    setSkip(0);
  }

  function handleClassificationStatusChange(newStatus: string) {
    setClassificationStatus(newStatus);
    setSkip(0);
  }

  return (
    <main className="min-h-screen bg-gray-100 px-3 py-5 sm:px-6 sm:py-8">
      <div className="mx-auto w-full max-w-7xl">

        {/* Page Header */}
        <div className="mb-5 sm:mb-6">
          <h1 className="text-xl font-bold text-gray-900 sm:text-2xl">
            Tickets
          </h1>

          <p className="mt-1 text-sm text-gray-600">
            Manage customer support tickets.
          </p>
        </div>

        {/* Filters */}
        <div className="mb-5">
          <TicketFilters
            status={status}
            queueId={queueId}
            classificationStatus={classificationStatus}
            onStatusChange={handleStatusChange}
            onQueueChange={handleQueueChange}
            onClassificationStatusChange={
              handleClassificationStatusChange
            }
          />
        </div>

        {/* Loading */}
        {loading && (
          <div className="rounded-xl bg-white py-12 text-center shadow-sm">
            <div className="mx-auto h-7 w-7 animate-spin rounded-full border-2 border-blue-600 border-t-transparent" />

            <p className="mt-3 text-sm text-gray-600">
              Loading tickets...
            </p>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Ticket Table and Pagination */}
        {!loading && !error && (
          <div className="overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm">

            {/* Horizontal scrolling for smaller screens */}
            <div className="w-full overflow-x-auto">
              <TicketTable tickets={tickets} />
            </div>

            <div className="border-t border-gray-200">
              <TicketPagination
                skip={skip}
                pageSize={PAGE_SIZE}
                currentCount={tickets.length}
                loading={loading}
                onPrevious={() =>
                  setSkip((current) =>
                    Math.max(0, current - PAGE_SIZE)
                  )
                }
                onNext={() =>
                  setSkip((current) => current + PAGE_SIZE)
                }
              />
            </div>
          </div>
        )}
      </div>
    </main>
  );
}