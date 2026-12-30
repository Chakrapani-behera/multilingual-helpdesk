"use client";

import { useEffect, useState, Suspense } from "react";
import { useParams } from "next/navigation";

import { apiRequest } from "@/lib/api";
import type { TicketDetail, Queue } from "@/types/ticket";

import ClassificationReview from "@/components/tickets/ClassificationReview";
import TicketHeader from "@/components/tickets/TicketHeader";
import TicketSLA from "@/components/tickets/TicketSLA";
import TicketConversation from "@/components/tickets/TicketConversation";
import TicketReplyForm from "@/components/tickets/TicketReplyForm";
import TicketStatusActions from "@/components/tickets/TicketStatusActions";
import ManualClassificationForm from "@/components/tickets/ManualClassificationForm";

export default function TicketDetailPage() {
  return (
    <Suspense
      fallback={
        <main className="min-h-screen bg-gray-50 px-4 py-8 sm:px-6">
          <div className="mx-auto max-w-5xl">
            <p className="text-sm text-gray-600">
              Loading ticket...
            </p>
          </div>
        </main>
      }
    >
      <TicketDetailContent />
    </Suspense>
  );
}

function TicketDetailContent() {
  const params = useParams<{ id: string }>();
  const ticketId = Number(params.id);

  const [hasReviewed, setHasReviewed] = useState(false);
  const [ticket, setTicket] = useState<TicketDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refreshKey, setRefreshKey] = useState(0);
  const [queues, setQueues] = useState<Queue[]>([]);

  // Load queues
  useEffect(() => {
    async function loadQueues() {
      try {
        const data = await apiRequest<Queue[]>("/api/queues/");
        setQueues(data);
      } catch (err) {
        console.error("Failed to load queues:", err);
      }
    }

    loadQueues();
  }, []);

  // Load ticket details
  useEffect(() => {
    async function loadTicket() {
      setLoading(true);
      setError("");

      try {
        const data = await apiRequest<TicketDetail>(
          `/api/tickets/${ticketId}`
        );

        setTicket(data);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load ticket details."
        );
      } finally {
        setLoading(false);
      }
    }

    if (!Number.isInteger(ticketId) || ticketId <= 0) {
      setError("Invalid ticket ID.");
      setLoading(false);
      return;
    }

    loadTicket();
  }, [ticketId, refreshKey]);

  // Loading state
  if (loading) {
    return (
      <main className="flex min-h-screen items-start justify-center bg-gray-50 px-4 py-16 sm:px-6">
        <div className="w-full max-w-5xl rounded-xl bg-white p-6 text-center shadow-sm">
          <div className="mx-auto h-7 w-7 animate-spin rounded-full border-2 border-blue-600 border-t-transparent" />
          <p className="mt-3 text-sm text-gray-600">
            Loading ticket details...
          </p>
        </div>
      </main>
    );
  }

  // Error state
  if (error) {
    return (
      <main className="min-h-screen bg-gray-50 px-4 py-8 sm:px-6">
        <div className="mx-auto max-w-5xl rounded-xl border border-red-200 bg-red-50 p-4 sm:p-6">
          <p className="text-sm text-red-600">{error}</p>
        </div>
      </main>
    );
  }

  // Ticket not found
  if (!ticket) {
    return (
      <main className="min-h-screen bg-gray-50 px-4 py-8 sm:px-6">
        <div className="mx-auto max-w-5xl rounded-xl border border-gray-200 bg-white p-6">
          <p className="text-sm text-gray-600">
            Ticket not found.
          </p>
        </div>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-gray-50 px-3 py-5 sm:px-6 sm:py-8">
      <div className="mx-auto w-full max-w-5xl space-y-4 sm:space-y-6">

        {/* Ticket Information */}
        <section className="min-w-0 rounded-xl">
          <TicketHeader ticket={ticket} />
        </section>

        {/* SLA Information */}
        <section className="min-w-0 rounded-xl">
          <TicketSLA
            firstResponseDueAt={ticket.first_response_due_at}
            resolutionDueAt={ticket.resolution_due_at}
            firstResponseSlaStatus={ticket.first_response_sla_status}
            resolutionSlaStatus={ticket.resolution_sla_status}
            firstResponseRemainingSeconds={
              ticket.first_response_remaining_seconds
            }
            resolutionRemainingSeconds={
              ticket.resolution_remaining_seconds
            }
          />
        </section>

        {/* Ticket Status Actions */}
        <section className="min-w-0">
          <TicketStatusActions
            ticketId={ticket.id}
            currentStatus={ticket.status}
            onStatusUpdated={() =>
              setRefreshKey((prev) => prev + 1)
            }
          />
        </section>

        {/* Manual Classification */}
        {(ticket.classification_status === "pending" ||
          ticket.classification_status === "failed") && (
          <section className="min-w-0">
            <ManualClassificationForm
              ticketId={ticket.id}
              onClassificationUpdated={() =>
                setRefreshKey((prev) => prev + 1)
              }
            />
          </section>
        )}

        {/* AI Classification Review */}
        {ticket.classification_status === "completed" && (
          <section className="min-w-0">
            <ClassificationReview
              ticket={ticket}
              queues={queues}
              hasReviewed={hasReviewed}
              onReviewed={() => {
                setHasReviewed(true);
                setRefreshKey((prev) => prev + 1);
              }}
            />
          </section>
        )}

        {/* Customer and Agent Conversation */}
        <section className="min-w-0">
          <TicketConversation messages={ticket.messages} />
        </section>

        {/* Reply and Internal Note Form */}
        <section className="min-w-0">
          <TicketReplyForm
            ticketId={ticket.id}
            onMessageSent={() =>
              setRefreshKey((prev) => prev + 1)
            }
          />
        </section>

      </div>
    </main>
  );
}