"use client";

import type { RoutingAccuracyReport } from "@/types/report";
import ReportStatCard from "./ReportStatCard";

interface RoutingAccuracyProps {
  report: RoutingAccuracyReport;
}

export default function RoutingAccuracy({
  report,
}: RoutingAccuracyProps) {
  return (
    <section>
      <h2 className="mb-4 text-xl font-semibold text-gray-900">
        Routing Accuracy
      </h2>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <ReportStatCard
          title="Total Evaluated"
          value={report.total_evaluated}
          description="Tickets reviewed by agents"
        />

        <ReportStatCard
          title="Correct Predictions"
          value={report.correct_predictions}
          description="Tickets routed correctly"
        />

        <ReportStatCard
          title="Incorrect Predictions"
          value={report.incorrect_predictions}
          description="Tickets requiring correction"
        />

        <ReportStatCard
          title="Routing Accuracy"
          value={
            report.routing_accuracy_percentage !== null
              ? `${report.routing_accuracy_percentage}%`
              : "N/A"
          }
          description="Percentage of correct predictions"
        />
      </div>
    </section>
  );
}