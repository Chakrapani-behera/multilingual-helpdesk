"use client";

import { useRouter } from "next/navigation";
import type { Ticket } from "@/types/ticket";
import TicketStatusBadge from "./TicketStatusBadge";

interface TicketTableProps {
  tickets: Ticket[];
}

export default function TicketTable({ tickets }: TicketTableProps) {
  const router = useRouter();

  if (tickets.length === 0) {
    return (
      <div className="rounded-lg bg-white p-8 text-center text-gray-500 shadow-sm">
        No tickets found.
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-lg bg-white shadow-sm">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="px-5 py-4">Ticket</th>
              <th className="px-5 py-4">Customer</th>
              <th className="px-5 py-4">Language</th>
              <th className="px-5 py-4">Category</th>
              <th className="px-5 py-4">Urgency</th>
              <th className="px-5 py-4">Queue</th>
              <th className="px-5 py-4">Status</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-gray-100">
            {tickets.map((ticket) => (
              <tr
                key={ticket.id}
                onClick={() => router.push(`/tickets/${ticket.id}`)}
                className="cursor-pointer hover:bg-gray-50"
              >
                <td className="px-5 py-4 font-medium text-blue-600">
                  {ticket.ticket_number}
                </td>

                <td className="px-5 py-4">
                  <p className="font-medium text-gray-900">
                    {ticket.customer_name}
                  </p>
                  <p className="text-gray-500">
                    {ticket.customer_email}
                  </p>
                </td>

                <td className="px-5 py-4 capitalize text-gray-700">
                  {ticket.language ?? "Unknown"}
                </td>

                <td className="px-5 py-4 capitalize text-gray-700">
                  {ticket.category ?? "Unclassified"}
                </td>

                <td className="px-5 py-4 capitalize text-gray-700">
                  {ticket.urgency ?? "Unknown"}
                </td>

                <td className="px-5 py-4 text-gray-700">
                  {ticket.queue?.name ?? "Unassigned"}
                </td>

                <td className="px-5 py-4">
                  <TicketStatusBadge status={ticket.status} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}