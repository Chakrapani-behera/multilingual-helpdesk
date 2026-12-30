"use client";

import { useRouter } from "next/navigation";
import type { Ticket } from "@/types/ticket";
import TicketStatusBadge from "./TicketStatusBadge";

interface TicketHeaderProps {
  ticket: Ticket;
}

export default function TicketHeader({ ticket }: TicketHeaderProps) {
  const router = useRouter();

  return (
    <div className="rounded-lg bg-white p-6 shadow-sm">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {ticket.ticket_number}
          </h1>

          <p className="mt-1 text-sm text-gray-500">
            Created on{" "}
            {new Date(ticket.created_at).toLocaleString()}
          </p>
        </div>

        <button
          onClick={() => router.push("/tickets")}
          className="rounded-lg border border-gray-300 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
        >
          Back to tickets
        </button>
      </div>

      <div className="grid grid-cols-1 gap-5 border-t border-gray-100 pt-5 sm:grid-cols-2 lg:grid-cols-4">
        <div>
          <p className="text-sm text-gray-500">Customer</p>
          <p className="mt-1 font-medium text-gray-900">
            {ticket.customer_name}
          </p>
          <p className="text-sm text-gray-600">
            {ticket.customer_email}
          </p>
        </div>

        <div>
          <p className="text-sm text-gray-500">Category</p>
          <p className="mt-1 font-medium capitalize text-gray-900">
            {ticket.category ?? "Unclassified"}
          </p>
        </div>

        <div>
          <p className="text-sm text-gray-500">Urgency</p>
          <p className="mt-1 font-medium capitalize text-gray-900">
            {ticket.urgency ?? "Unknown"}
          </p>
        </div>

        <div>
          <p className="text-sm text-gray-500">Queue</p>
          <p className="mt-1 font-medium text-gray-900">
            {ticket.queue?.name ?? "Unassigned"}
          </p>
        </div>

        <div>
          <p className="text-sm text-gray-500">Language</p>
          <p className="mt-1 font-medium capitalize text-gray-900">
            {ticket.language ?? "Unknown"}
          </p>
        </div>

        <div>
          <p className="text-sm text-gray-500">Confidence</p>
          <p className="mt-1 font-medium text-gray-900">
            {ticket.confidence !== null
              ? `${(ticket.confidence * 100).toFixed(1)}%`
              : "Unknown"}
          </p>
        </div>

        <div>
          <p className="text-sm text-gray-500">Status</p>
          <div className="mt-2">
            <TicketStatusBadge status={ticket.status} />
          </div>
        </div>
      </div>
    </div>
  );
}