"use client";

import {
  Suspense,
  useEffect,
  useState,
  type FormEvent,
} from "react";

import {
  useParams,
  useSearchParams,
  useRouter,
} from "next/navigation";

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

export default function TicketConversationPage() {
  return (
    <Suspense
      fallback={
        <main className="flex min-h-screen items-center justify-center bg-slate-100 px-4">
          <p className="text-center text-sm text-slate-500">
            Loading ticket conversation...
          </p>
        </main>
      }
    >
      <TicketConversationContent />
    </Suspense>
  );
}

function TicketConversationContent() {
  const params = useParams<{ ticket_number: string }>();

  const searchParams = useSearchParams();

  const router = useRouter();

  const ticketNumber = params.ticket_number;

  const email = searchParams.get("email") || "";

  const [ticket, setTicket] = useState<Ticket | null>(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  const [messageContent, setMessageContent] = useState("");

  const [sending, setSending] = useState(false);

  const [sendError, setSendError] = useState("");

  // Fetch ticket conversation
  useEffect(() => {
    async function fetchConversation() {
      if (!email) {
        setError("Email address is missing.");
        setLoading(false);
        return;
      }

      try {
        const query = new URLSearchParams({
          email: email,
        });

        const data = await apiRequest<Ticket>(
          `/api/public/tickets/${encodeURIComponent(ticketNumber)}?${query.toString()}`
        );

        setTicket(data);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load conversation."
        );
      } finally {
        setLoading(false);
      }
    }

    fetchConversation();
  }, [ticketNumber, email]);

  // Send customer message
  async function handleSendMessage(
    e: FormEvent<HTMLFormElement>
  ) {
    e.preventDefault();

    if (!messageContent.trim()) {
      return;
    }

    if (!email) {
      setSendError("Email address is missing.");
      return;
    }

    setSending(true);
    setSendError("");

    try {
      const query = new URLSearchParams({
        email: email,
      });

      const newMessage = await apiRequest<Message>(
        `/api/public/tickets/${encodeURIComponent(ticketNumber)}/messages?${query.toString()}`,
        {
          method: "POST",
          body: JSON.stringify({
            content: messageContent.trim(),
          }),
        }
      );

      // Add the new message to the existing conversation.
      setTicket((previous) => {
        if (!previous) {
          return previous;
        }

        return {
          ...previous,
          messages: [...previous.messages, newMessage],
        };
      });

      // Clear the input after successful submission.
      setMessageContent("");

    } catch (err) {
      setSendError(
        err instanceof Error
          ? err.message
          : "Unable to send your message."
      );
    } finally {
      setSending(false);
    }
  }

  function formatDate(date: string) {
    return new Date(date).toLocaleString();
  }

  return (
    <main className="flex min-h-screen justify-center bg-slate-100 px-4 py-6 sm:py-10">
      <div className="w-full min-w-0 max-w-2xl">

        {/* Header */}
        <div className="mb-6 text-center sm:mb-8">

          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-blue-600 text-xl font-bold text-white sm:mb-4 sm:h-14 sm:w-14 sm:text-2xl">
            H
          </div>

          <h1 className="text-xl font-bold text-slate-900 sm:text-2xl">
            Ticket Conversation
          </h1>

          <p className="mt-2 text-sm text-slate-500">
            View messages and updates from our support team.
          </p>

        </div>

        {/* Loading */}
        {loading && (
          <div className="rounded-2xl bg-white p-5 text-center shadow-lg sm:p-8">
            <p className="text-sm text-slate-500">
              Loading conversation...
            </p>
          </div>
        )}

        {/* Error */}
        {!loading && error && (
          <div
            role="alert"
            className="rounded-2xl border border-red-200 bg-white p-5 text-center shadow-lg sm:p-8"
          >
            <p className="wrap-break-word text-sm text-red-600">
              {error}
            </p>
          </div>
        )}

        {/* Conversation */}
        {!loading && ticket && (
          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-lg sm:p-8">

            {/* Ticket Information */}
            <div className="mb-5 sm:mb-6">

              <p className="text-sm text-slate-500">
                Ticket Number
              </p>

              <h2 className="break-all text-lg font-bold text-slate-900 sm:text-xl">
                #{ticket.ticket_number}
              </h2>

              <p className="mt-2 text-sm text-slate-500">
                Status:{" "}
                <span className="font-semibold capitalize text-blue-600">
                  {ticket.status.replace("_", " ")}
                </span>
              </p>

            </div>

            <hr className="mb-5 border-slate-200 sm:mb-6" />

            {/* Conversation History */}
            <h3 className="mb-4 text-base font-bold text-slate-900 sm:mb-5 sm:text-lg">
              Conversation History
            </h3>

            <div className="space-y-3 sm:space-y-4">

              {ticket.messages.map((message, index) => (
                <div
                  key={`${message.created_at}-${index}`}
                  className={`max-w-[95%] rounded-xl border p-3 sm:max-w-[90%] sm:p-4 ${
                    message.sender_type === "customer"
                      ? "ml-auto border-blue-200 bg-blue-50"
                      : "mr-auto border-slate-200 bg-slate-50"
                  }`}
                >

                  <div className="mb-2 flex flex-wrap items-center justify-between gap-1 sm:gap-3">

                    <p className="text-sm font-semibold capitalize text-slate-800">
                      {message.sender_type}
                    </p>

                    <p className="text-xs text-slate-400">
                      {formatDate(message.created_at)}
                    </p>

                  </div>

                  <p className="whitespace-pre-wrap text-sm leading-6 text-slate-700 [wrap-anywhere]">
                    {message.content}
                  </p>

                </div>
              ))}

              {ticket.messages.length === 0 && (
                <p className="rounded-lg bg-slate-50 p-4 text-center text-sm text-slate-500 sm:p-5">
                  No public messages available yet.
                </p>
              )}

            </div>

            {/* Customer Reply Form */}
            {ticket.status !== "closed" && (
              <form
                onSubmit={handleSendMessage}
                className="mt-6 border-t border-slate-200 pt-5 sm:mt-8 sm:pt-6"
              >

                <h3 className="mb-3 text-base font-bold text-slate-900 sm:text-lg">
                  Send a Message
                </h3>

                <textarea
                  value={messageContent}
                  onChange={(e) => setMessageContent(e.target.value)}
                  placeholder="Write your message..."
                  rows={4}
                  maxLength={5000}
                  required
                  className="w-full rounded-lg border border-slate-300 p-3 text-base text-slate-900 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100 sm:p-4 sm:text-sm"
                />

                <div className="mt-1 text-right text-xs text-slate-400">
                  {messageContent.length}/5000
                </div>

                {sendError && (
                  <p
                    role="alert"
                    className="mt-2 wrap-break-word text-sm text-red-600"
                  >
                    {sendError}
                  </p>
                )}

                <button
                  type="submit"
                  disabled={sending || !messageContent.trim()}
                  className="mt-3 w-full rounded-lg bg-blue-600 py-3 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {sending ? "Sending..." : "Send Message"}
                </button>

              </form>
            )}

            {/* Closed Ticket Message */}
            {ticket.status === "closed" && (
              <div className="mt-6 rounded-lg bg-slate-100 p-4 text-center text-sm text-slate-600 sm:mt-8">
                This ticket is closed. You cannot send additional messages.
              </div>
            )}

            {/* Back Button */}
            <div className="mt-6 sm:mt-8">
              <button
                onClick={() => router.back()}
                className="w-full rounded-lg border border-slate-300 py-3 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
              >
                ← Back to Ticket Details
              </button>
            </div>

          </div>
        )}

        {/* Navigation */}
        <div className="mt-6 text-center">
          <Link
            href="/customer"
            className="text-sm font-medium text-blue-600 hover:underline"
          >
            Back to Customer Portal
          </Link>
        </div>

        <p className="mt-6 text-center text-xs text-slate-400">
          Multilingual Helpdesk · Customer Portal
        </p>

      </div>
    </main>
  );
}