import type { TicketMessage } from "@/types/ticket";

interface TicketConversationProps {
  messages: TicketMessage[];
}

export default function TicketConversation({
  messages,
}: TicketConversationProps) {
  if (messages.length === 0) {
    return (
      <div className="rounded-lg bg-white p-6 text-center text-gray-500">
        No messages available.
      </div>
    );
  }

  return (
    <div className="rounded-lg bg-white p-6 shadow-sm">
      <h2 className="mb-5 text-lg font-semibold text-gray-900">
        Conversation
      </h2>

      <div className="space-y-4">
        {messages.map((message) => {
          const isInternal = message.is_internal;
          const isCustomer = message.sender_type === "customer";

          return (
            <div
              key={message.id}
              className={`rounded-lg border p-4 ${
                isInternal
                  ? "border-yellow-200 bg-yellow-50"
                  : isCustomer
                    ? "border-blue-100 bg-blue-50"
                    : "border-green-100 bg-green-50"
              }`}
            >
              <div className="mb-2 flex items-center justify-between">
                <span className="text-sm font-semibold capitalize text-gray-800">
                  {isInternal
                    ? "Internal note"
                    : isCustomer
                      ? "Customer"
                      : "Agent"}
                </span>

                <span className="text-xs text-gray-500">
                  {new Date(message.created_at).toLocaleString()}
                </span>
              </div>

              <p className="whitespace-pre-wrap text-sm leading-6 text-gray-800">
                {message.content}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}