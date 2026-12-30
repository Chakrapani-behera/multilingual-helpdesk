"use client";

interface TicketFiltersProps {
  status: string;
  queueId: string;
  classificationStatus: string;
  onStatusChange: (status: string) => void;
  onQueueChange: (queueId: string) => void;
  onClassificationStatusChange: (status: string) => void;
}

const statuses = [
  "all",
  "open",
  "in_progress",
  "resolved",
  "closed",
];

const queues = [
  { id: 1, name: "Security" },
  { id: 2, name: "Technical" },
  { id: 3, name: "Billing" },
  { id: 4, name: "Account" },
  { id: 5, name: "General" },
  { id: 6, name: "Triage" },
];

export default function TicketFilters({
  status,
  queueId,
  classificationStatus,
  onStatusChange,
  onQueueChange,
  onClassificationStatusChange,
}: TicketFiltersProps) {
  return (
    <div className="mb-5 flex flex-wrap items-center gap-5">
      <div className="flex items-center gap-3">
        <label
          htmlFor="status"
          className="text-sm font-medium text-gray-700"
        >
          Status:
        </label>

        <select
          id="status"
          value={status}
          onChange={(e) => onStatusChange(e.target.value)}
          className="rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-800"
        >
          {statuses.map((item) => (
            <option key={item} value={item}>
              {item === "all"
                ? "All statuses"
                : item.replace("_", " ")}
            </option>
          ))}
        </select>
      </div>

      <div className="flex items-center gap-3">
        <label
          htmlFor="queue"
          className="text-sm font-medium text-gray-700"
        >
          Queue:
        </label>

        <select
          id="queue"
          value={queueId}
          onChange={(e) => onQueueChange(e.target.value)}
          className="rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-800"
        >
          <option value="all">All queues</option>

          {queues.map((queue) => (
            <option key={queue.id} value={queue.id}>
              {queue.name}
            </option>
          ))}
        </select>
      </div>
      <div className="flex items-center gap-3">
        <label
          htmlFor="classificationStatus"
          className="text-sm font-medium text-gray-700"
        >
          Classification Status:
        </label>

        <select
          id="classificationStatus"
          value={classificationStatus}
          onChange={(e) =>
            onClassificationStatusChange(e.target.value)
          }
          className="rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-800"
        >
          <option value="all">All classifications</option>
          <option value="pending">Pending</option>
          <option value="failed">Failed</option>
          <option value="completed">Completed</option>
        </select>
      </div>
    </div>
  );
}
         