"use client";

import { useState } from "react";
import { apiRequest } from "@/lib/api";

interface TicketReplyFormProps {
  ticketId: number;
  onMessageSent: () => void;
}

interface DraftResponse {
  ticket_id: number;
  language: string;
  draft_reply: string;
}

export default function TicketReplyForm({
  ticketId,
  onMessageSent,
}: TicketReplyFormProps) {
  const [content, setContent] = useState("");
  const [isInternal, setIsInternal] = useState(false);

  const [sending, setSending] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function handleSend() {
    if (!content.trim()) {
      setError("Please enter a message.");
      return;
    }

    setSending(true);
    setError("");
    setSuccess("");

    try {
      await apiRequest(`/api/tickets/${ticketId}/messages`, {
        method: "POST",
        body: JSON.stringify({
          content: content.trim(),
          is_internal: isInternal,
        }),
      });

      setContent("");
      setSuccess(
        isInternal
          ? "Internal note added successfully."
          : "Reply sent successfully."
      );

      onMessageSent();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to send message."
      );
    } finally {
      setSending(false);
    }
  }

  async function handleGenerateDraft() {
    setGenerating(true);
    setError("");
    setSuccess("");

    try {
      const data = await apiRequest<DraftResponse>(
        `/api/tickets/${ticketId}/draft-reply`,
        {
          method: "POST",
        }
      );

      setContent(data.draft_reply);
      setIsInternal(false);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to generate reply."
      );
    } finally {
      setGenerating(false);
    }
  }

  return (
    <div className="rounded-lg bg-white p-6 shadow-sm">
      <h2 className="mb-4 text-lg font-semibold text-gray-900">
        Reply to Ticket
      </h2>

      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <label className="flex items-center gap-2 text-sm text-gray-700">
          <input
            type="checkbox"
            checked={isInternal}
            onChange={(e) => setIsInternal(e.target.checked)}
            className="h-4 w-4"
          />
          Add as internal note
        </label>

        <button
          type="button"
          onClick={handleGenerateDraft}
          disabled={generating || sending || isInternal}
          className="rounded-lg border border-purple-300 px-4 py-2 text-sm font-medium text-purple-700 hover:bg-purple-50 disabled:opacity-50"
        >
          {generating ? "Generating..." : "Generate AI Draft"}
        </button>
      </div>

      <textarea
        value={content}
        onChange={(e) => setContent(e.target.value)}
        placeholder={
          isInternal
            ? "Write an internal note for other agents..."
            : "Write a reply to the customer..."
        }
        rows={6}
        className="w-full rounded-lg border border-gray-300 p-3 text-sm text-gray-800 outline-none focus:border-blue-500"
      />

      {error && (
        <p className="mt-3 rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </p>
      )}

      {success && (
        <p className="mt-3 rounded-lg bg-green-50 p-3 text-sm text-green-700">
          {success}
        </p>
      )}

      <div className="mt-4 flex justify-end">
        <button
          type="button"
          onClick={handleSend}
          disabled={sending || generating || !content.trim()}
          className="rounded-lg bg-blue-600 px-5 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {sending
            ? "Sending..."
            : isInternal
              ? "Add Internal Note"
              : "Send Reply"}
        </button>
      </div>
    </div>
  );
}