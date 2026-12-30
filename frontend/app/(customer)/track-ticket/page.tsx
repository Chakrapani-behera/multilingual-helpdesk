"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { apiRequest } from "@/lib/api";

interface Message {
  sender_type: string;
  content: string;
  created_at: string;
}

interface Ticket {
  ticket_number: string;
  status: string;
  category: string | null;
  created_at: string;
  resolved_at: string | null;
  messages: Message[];
}

export default function TrackTicketPage() {
  const [ticketNumber, setTicketNumber] = useState("");
  const [email, setEmail] = useState("");

  const [ticket, setTicket] = useState<Ticket | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleTrackTicket(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();

    setError("");
    setTicket(null);
    setLoading(true);

    try {
      const params = new URLSearchParams({
        email: email.trim(),
      });

      const data = await apiRequest<Ticket>(
        `/api/public/tickets/${encodeURIComponent(ticketNumber.trim())}?${params.toString()}`
      );

      setTicket(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to find your ticket."
      );
    } finally {
      setLoading(false);
    }
  }

  function formatDate(date: string) {
    return new Date(date).toLocaleString();
  }

  function getStatusStyle(status: string) {
    switch (status) {
      case "open":
        return "bg-blue-100 text-blue-700";

      case "in_progress":
        return "bg-amber-100 text-amber-700";

      case "resolved":
        return "bg-green-100 text-green-700";

      case "closed":
        return "bg-slate-200 text-slate-700";

      default:
        return "bg-gray-100 text-gray-700";
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-100 px-4 py-10">
      <div className="w-full max-w-2xl">

        {/* Header */}
        <div className="mb-8 text-center">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-xl bg-blue-600 text-2xl font-bold text-white">
            H
          </div>

          <h1 className="text-2xl font-bold text-slate-900">
            Helpdesk Portal
          </h1>

          <p className="mt-2 text-sm text-slate-500">
            Track your support ticket
          </p>
        </div>

        {/* Tracking Form */}
        <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-lg">

          <div className="mb-6">
            <h2 className="text-xl font-bold text-slate-900">
              Track Your Ticket
            </h2>

            <p className="mt-2 text-sm text-slate-500">
              Enter your ticket number and registered email address
              to view the latest updates.
            </p>
          </div>

          <form onSubmit={handleTrackTicket} className="space-y-5">

            {/* Ticket Number */}
            <div>
              <label
                htmlFor="ticketNumber"
                className="mb-2 block text-sm font-medium text-slate-700"
              >
                Ticket Number
              </label>

              <input
                id="ticketNumber"
                type="text"
                value={ticketNumber}
                onChange={(e) => setTicketNumber(e.target.value)}
                placeholder="TKT-12AB15A6"
                required
                className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              />
            </div>

            {/* Email */}
            <div>
              <label
                htmlFor="email"
                className="mb-2 block text-sm font-medium text-slate-700"
              >
                Email Address
              </label>

              <input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="customer@example.com"
                required
                className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm text-slate-900 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              />
            </div>

            {/* Error */}
            {error && (
              <div
                role="alert"
                className="rounded-lg bg-red-50 p-3 text-sm text-red-600"
              >
                {error}
              </div>
            )}

            {/* Submit */}
            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg bg-blue-600 py-3 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? "Checking ticket..." : "Track Ticket"}
            </button>

          </form>
        </div>

        {/* Ticket Details */}
        {ticket && (
          <div className="mt-6 rounded-2xl border border-slate-200 bg-white p-8 shadow-lg">

            <div className="mb-6 flex flex-wrap items-center justify-between gap-3">

              <div>
                <p className="text-sm text-slate-500">
                  Ticket Number
                </p>

                <h2 className="text-xl font-bold text-slate-900">
                  #{ticket.ticket_number}
                </h2>
              </div>

              <span
                className={`rounded-full px-4 py-2 text-xs font-semibold capitalize ${getStatusStyle(ticket.status)}`}
              >
                {ticket.status.replace("_", " ")}
              </span>

            </div>

            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">

              {/* Category */}
              <div>
                <p className="text-sm text-slate-500">
                  Category
                </p>

                <p className="mt-1 font-semibold capitalize text-slate-900">
                  {ticket.category || "Not classified"}
                </p>
              </div>

              {/* Created At */}
              <div>
                <p className="text-sm text-slate-500">
                  Created At
                </p>

                <p className="mt-1 font-semibold text-slate-900">
                  {formatDate(ticket.created_at)}
                </p>
              </div>

              {/* Resolved At */}
              <div>
                <p className="text-sm text-slate-500">
                  Resolved At
                </p>

                <p className="mt-1 font-semibold text-slate-900">
                  {ticket.resolved_at
                    ? formatDate(ticket.resolved_at)
                    : "Not resolved yet"}
                </p>
              </div>

            </div>

            {/* View Conversation */}
            <div className="mt-6">
              <Link
                href={`/track-ticket/${encodeURIComponent(ticket.ticket_number)}?email=${encodeURIComponent(email.trim())}`}
                className="block w-full rounded-lg bg-blue-600 py-3 text-center text-sm font-semibold text-white transition hover:bg-blue-700"
              >
                View Conversation
              </Link>
            </div>

          </div>
        )}

        {/* Navigation */}
        <div className="mt-6 text-center">
          <Link
            href="/customer"
            className="text-sm font-medium text-blue-600 hover:underline"
          >
            ← Back to Customer Portal
          </Link>
        </div>

        <p className="mt-6 text-center text-xs text-slate-400">
          Multilingual Helpdesk · Customer Portal
        </p>

      </div>
    </main>
  );
}