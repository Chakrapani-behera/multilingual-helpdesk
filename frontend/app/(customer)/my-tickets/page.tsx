"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { apiRequest } from "@/lib/api";
import { getSavedCustomerTickets } from "@/lib/customerTickets";

interface PublicTicket {
  ticket_number: string;
  status: string;
  category: string | null;
  created_at: string;
  resolved_at: string | null;
}

interface CustomerTicket extends PublicTicket {
  email: string;
}

export default function MyTicketsPage() {
  const [tickets, setTickets] = useState<CustomerTicket[]>([]);
  const [loading, setLoading] = useState(true);
  const [errorCount, setErrorCount] = useState(0);

  useEffect(() => {
    let cancelled = false;

    async function loadTickets() {
      try {
        const savedTickets = getSavedCustomerTickets();

        if (savedTickets.length === 0) {
          return;
        }

        const results = await Promise.allSettled(
          savedTickets.map(async (savedTicket) => {
            const query = new URLSearchParams({
              email: savedTicket.email,
            });

            const ticket = await apiRequest<PublicTicket>(
              `/api/public/tickets/${encodeURIComponent(
                savedTicket.ticket_number
              )}?${query.toString()}`
            );

            return {
              ...ticket,
              email: savedTicket.email,
            };
          })
        );

        if (cancelled) return;

        const successfulTickets = results
          .filter(
            (result): result is PromiseFulfilledResult<CustomerTicket> =>
              result.status === "fulfilled"
          )
          .map((result) => result.value);

        const failedCount = results.filter(
          (result) => result.status === "rejected"
        ).length;

        setTickets(successfulTickets);
        setErrorCount(failedCount);
      } catch {
        if (!cancelled) {
          setErrorCount(1);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadTickets();

    return () => {
      cancelled = true;
    };
  }, []);

  function getStatusStyle(status: string) {
    switch (status.toLowerCase()) {
      case "open":
        return "bg-blue-100 text-blue-700";

      case "in_progress":
        return "bg-yellow-100 text-yellow-700";

      case "resolved":
        return "bg-green-100 text-green-700";

      case "closed":
        return "bg-slate-200 text-slate-700";

      default:
        return "bg-gray-100 text-gray-700";
    }
  }

  return (
    <main className="min-h-screen bg-slate-100 px-4 py-6 sm:py-10">
      <div className="mx-auto max-w-4xl">

        {/* Header */}
        <div className="mb-6 sm:mb-8">
          <Link
            href="/customer"
            className="text-sm font-medium text-blue-600 hover:underline"
          >
            ← Back to Customer Portal
          </Link>

          <h1 className="mt-4 text-2xl font-bold text-slate-900 sm:mt-5 sm:text-3xl">
            My Tickets
          </h1>

          <p className="mt-2 text-sm text-slate-500 sm:text-base">
            View and track your previously submitted support requests.
          </p>
        </div>

        {/* Loading */}
        {loading && (
          <div className="rounded-xl border border-slate-200 bg-white p-6 text-center shadow-sm sm:p-10">
            <p className="text-slate-600">
              Loading your tickets...
            </p>
          </div>
        )}

        {/* No tickets */}
        {!loading && tickets.length === 0 && (
          <div className="rounded-xl border border-slate-200 bg-white p-6 text-center shadow-sm sm:p-10">
            <div className="text-4xl">🎫</div>

            <h2 className="mt-4 text-lg font-bold text-slate-900 sm:text-xl">
              No Tickets Found
            </h2>

            <p className="mt-2 text-sm text-slate-500">
              You haven't saved any tickets in this browser yet.
            </p>

            <div className="mt-6 flex flex-col justify-center gap-3 sm:flex-row">
              <Link
                href="/submit-ticket"
                className="rounded-lg bg-blue-600 px-5 py-3 text-center text-sm font-semibold text-white hover:bg-blue-700"
              >
                Submit a Ticket
              </Link>

              <Link
                href="/track-ticket"
                className="rounded-lg border border-slate-300 px-5 py-3 text-center text-sm font-semibold text-slate-700 hover:bg-slate-50"
              >
                Track Existing Ticket
              </Link>
            </div>
          </div>
        )}

        {/* Failed requests warning */}
        {!loading && errorCount > 0 && (
          <div className="mb-5 rounded-lg border border-yellow-200 bg-yellow-50 p-3 text-sm text-yellow-800 sm:p-4">
            Unable to retrieve {errorCount} saved ticket
            {errorCount > 1 ? "s" : ""}.
            You can try tracking {errorCount > 1 ? "them" : "it"} using
            your ticket number and email.
          </div>
        )}

        {/* Ticket List */}
        {!loading && tickets.length > 0 && (
          <div className="space-y-4 sm:space-y-5">
            {tickets.map((ticket) => (
              <div
                key={`${ticket.ticket_number}-${ticket.email}`}
                className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:p-6"
              >
                <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-start">

                  <div className="min-w-0">
                    <p className="text-sm text-slate-500">
                      Ticket Number
                    </p>

                    <h2 className="mt-1 break-all text-base font-bold text-slate-900 sm:text-lg">
                      {ticket.ticket_number}
                    </h2>

                    <p className="mt-3 wrap-break-word text-sm text-slate-600">
                      Category: {ticket.category || "Not classified"}
                    </p>

                    <p className="mt-1 text-sm text-slate-600">
                      Submitted:{" "}
                      {new Date(ticket.created_at).toLocaleDateString()}
                    </p>

                    {ticket.resolved_at && (
                      <p className="mt-1 text-sm text-slate-600">
                        Resolved:{" "}
                        {new Date(ticket.resolved_at).toLocaleDateString()}
                      </p>
                    )}
                  </div>

                  <span
                    className={`w-fit shrink-0 rounded-full px-3 py-1 text-xs font-semibold ${getStatusStyle(
                      ticket.status
                    )}`}
                  >
                    {ticket.status.replace("_", " ").toUpperCase()}
                  </span>
                </div>

                <div className="mt-4 border-t border-slate-100 pt-4 sm:mt-5">
                  <Link
                    href={`/track-ticket/${encodeURIComponent(
                      ticket.ticket_number
                    )}?email=${encodeURIComponent(ticket.email)}`}
                    className="text-sm font-semibold text-blue-600 hover:underline"
                  >
                    View Conversation →
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Submit another ticket */}
        {!loading && tickets.length > 0 && (
          <div className="mt-6 text-center sm:mt-8">
            <Link
              href="/submit-ticket"
              className="inline-block w-full rounded-lg bg-blue-600 px-6 py-3 text-sm font-semibold text-white hover:bg-blue-700 sm:w-auto"
            >
              Submit Another Ticket
            </Link>
          </div>
        )}

      </div>
    </main>
  );
}