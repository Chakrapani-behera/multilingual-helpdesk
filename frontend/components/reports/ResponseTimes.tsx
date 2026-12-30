"use client";

import type { ResponseTimeReport } from "@/types/report";
import ReportStatCard from "./ReportStatCard";

interface ResponseTimesProps {
  report: ResponseTimeReport;
}

function formatDuration(seconds: number | null): string {
  if (seconds === null) {
    return "N/A";
  }

  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const remainingSeconds = Math.floor(seconds % 60);

  if (hours > 0) {
    return `${hours}h ${minutes}m`;
  }

  if (minutes > 0) {
    return `${minutes}m ${remainingSeconds}s`;
  }

  return `${remainingSeconds}s`;
}

export default function ResponseTimes({
  report,
}: ResponseTimesProps) {
  return (
    <section>
      <h2 className="mb-4 text-xl font-semibold text-gray-900">
        Response Time Statistics
      </h2>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <ReportStatCard
          title="Tickets with First Response"
          value={report.tickets_with_first_response}
          description="Tickets that received an agent response"
        />

        <ReportStatCard
          title="Tickets Resolved"
          value={report.tickets_resolved}
          description="Tickets with a resolution timestamp"
        />

        <ReportStatCard
          title="Average First Response"
          value={formatDuration(
            report.average_first_response_seconds
          )}
          description="Average time before the first response"
        />

        <ReportStatCard
          title="Average Resolution"
          value={formatDuration(
            report.average_resolution_seconds
          )}
          description="Average time to resolve a ticket"
        />
      </div>
    </section>
  );
}