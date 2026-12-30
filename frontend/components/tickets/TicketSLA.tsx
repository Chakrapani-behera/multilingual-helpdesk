"use client";

import { useEffect, useState } from "react";

interface TicketSLAProps {
  firstResponseDueAt: string | null;
  resolutionDueAt: string | null;
  firstResponseSlaStatus: string | null;
  resolutionSlaStatus: string | null;
  firstResponseRemainingSeconds: number | null;
  resolutionRemainingSeconds: number | null;
}

function formatRemainingTime(seconds: number | null) {
  if (seconds === null) return "Not available";

  if (seconds <= 0) return "Deadline passed";

  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);

  if (hours >= 24) {
    const days = Math.floor(hours / 24);
    const remainingHours = hours % 24;

    return `${days}d ${remainingHours}h remaining`;
  }

  return `${hours}h ${minutes}m remaining`;
}

function formatDeadline(date: string | null) {
  if (!date) return "Not available";

  return new Date(date).toLocaleString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

function getStatusStyle(status: string | null) {
  switch (status?.toLowerCase()) {
    case "met":
    case "on_track":
      return "bg-green-100 text-green-700";

    case "at_risk":
      return "bg-yellow-100 text-yellow-700";

    case "breached":
      return "bg-red-100 text-red-700";

    default:
      return "bg-gray-100 text-gray-700";
  }
}

function SLACard({
  title,
  dueAt,
  status,
  remainingSeconds,
}: {
  title: string;
  dueAt: string | null;
  status: string | null;
  remainingSeconds: number | null;
}) {
  const [remaining, setRemaining] = useState(remainingSeconds);

  useEffect(() => {
    setRemaining(remainingSeconds);

    if (remainingSeconds === null || remainingSeconds <= 0 || status === "met") {
      return;
    }

    const interval = setInterval(() => {
      setRemaining((previous) =>
        previous === null ? null : Math.max(0, previous - 1)
      );
    }, 1000);

    return () => clearInterval(interval);
  }, [remainingSeconds, status]);

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <h3 className="text-sm font-semibold uppercase tracking-wide text-gray-500">
        {title}
      </h3>

      <p className="mt-4 text-sm text-gray-500">
        Deadline
      </p>

      <p className="mt-1 font-medium text-gray-800">
        {formatDeadline(dueAt)}
      </p>

      <p className="mt-4 text-2xl font-bold text-gray-900">
        {status?.toLowerCase() === "met"
        ? "Completed"
            : status?.toLowerCase() === "breached"
        ? "Deadline passed"
            : formatRemainingTime(remaining)}
      </p>

      <span
        className={`mt-4 inline-block rounded-full px-3 py-1 text-xs font-semibold ${getStatusStyle(status)}`}
      >
        {status?.replace("_", " ").toUpperCase() || "UNKNOWN"}
      </span>
    </div>
  );
}

export default function TicketSLA({
  firstResponseDueAt,
  resolutionDueAt,
  firstResponseSlaStatus,
  resolutionSlaStatus,
  firstResponseRemainingSeconds,
  resolutionRemainingSeconds,
}: TicketSLAProps) {
  return (
    <section className="grid grid-cols-1 gap-4 md:grid-cols-2">
      <SLACard
        title="First Response SLA"
        dueAt={firstResponseDueAt}
        status={firstResponseSlaStatus}
        remainingSeconds={firstResponseRemainingSeconds}
      />

      <SLACard
        title="Resolution SLA"
        dueAt={resolutionDueAt}
        status={resolutionSlaStatus}
        remainingSeconds={resolutionRemainingSeconds}
      />
    </section>
  );
}