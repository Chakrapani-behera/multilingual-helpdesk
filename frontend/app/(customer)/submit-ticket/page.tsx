"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { apiRequest } from "@/lib/api";
import { saveCustomerTicket } from "@/lib/customerTickets";

interface TicketResponse {
  id: number;
  ticket_number: string;
  customer_name: string;
  customer_email: string;
  original_message: string;
  status: string;
  queue_id: number;
}

export default function SubmitTicketPage() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [createdTicket, setCreatedTicket] =
    useState<TicketResponse | null>(null);

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();

    setError("");
    setCreatedTicket(null);
    setLoading(true);

    try {
      const ticket = await apiRequest<TicketResponse>("/api/tickets/", {
        method: "POST",
        body: JSON.stringify({
          customer_name: name.trim(),
          customer_email: email.trim(),
          message: message.trim(),
        }),
      });

      // Save the ticket reference in localStorage.
      saveCustomerTicket(
        ticket.ticket_number,
        ticket.customer_email
      );

      setCreatedTicket(ticket);
      setMessage("");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to submit your ticket. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-100 px-4 py-6 sm:py-10">
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-5 shadow-lg sm:p-8">

        <div className="mb-6 text-center sm:mb-8">
          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-blue-600 text-xl font-bold text-white sm:mb-4 sm:h-14 sm:w-14 sm:text-2xl">
            H
          </div>

          <h1 className="text-xl font-bold text-slate-900 sm:text-2xl">
            Submit a Ticket
          </h1>

          <p className="mt-2 text-sm text-slate-500">
            Describe your issue and our support team will help you.
          </p>
        </div>

        {createdTicket ? (
          <div className="rounded-xl border border-green-200 bg-green-50 p-4 text-center sm:p-6">
            <h2 className="text-base font-bold text-green-800 sm:text-lg">
              Ticket Submitted Successfully!
            </h2>

            <p className="mt-3 text-sm text-green-700">
              Your ticket number is:
            </p>

            <p className="mt-2 break-all text-lg font-bold text-green-900 sm:text-xl">
              {createdTicket.ticket_number}
            </p>

            <p className="mt-3 text-sm text-green-700">
              Your ticket has been saved. You can view it anytime from My Tickets.
            </p>

            <div className="mt-6 flex flex-col gap-3">
              <Link
                href="/my-tickets"
                className="inline-block rounded-lg bg-blue-600 px-5 py-3 text-center text-sm font-semibold text-white hover:bg-blue-700"
              >
                View My Tickets
              </Link>

              <Link
                href="/track-ticket"
                className="inline-block rounded-lg border border-blue-600 px-5 py-3 text-center text-sm font-semibold text-blue-600 hover:bg-blue-50"
              >
                Track Your Ticket
              </Link>
              <button type="button"
              onClick={() => setCreatedTicket(null)}
              className="w-full rounded-lg border border-slate-300 px-5 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50"
              >
                Submit Another Ticket
            </button>

            </div>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4 sm:space-y-5">

            <div>
              <label className="mb-2 block text-sm font-medium text-slate-700">
                Full Name
              </label>

              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                minLength={2}
                maxLength={100}
                required
                placeholder="Enter your name"
                className="w-full rounded-lg border border-slate-300 px-3 py-3 text-base text-slate-900 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100 sm:px-4"
              />
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium text-slate-700">
                Email Address
              </label>

              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                maxLength={150}
                required
                placeholder="Enter your email"
                className="w-full rounded-lg border border-slate-300 px-3 py-3 text-base text-slate-900 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100 sm:px-4"
              />
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium text-slate-700">
                Describe Your Issue
              </label>

              <textarea
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                minLength={5}
                maxLength={5000}
                required
                rows={5}
                placeholder="Describe your problem in English, Hindi, or Bangla..."
                className="w-full resize-y rounded-lg border border-slate-300 px-3 py-3 text-base text-slate-900 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100 sm:px-4"
              />
            </div>

            {error && (
              <p className="wrap-break-word rounded-lg bg-red-50 p-3 text-sm text-red-600">
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg bg-blue-600 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? "Submitting..." : "Submit Ticket"}
            </button>

          </form>
        )}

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