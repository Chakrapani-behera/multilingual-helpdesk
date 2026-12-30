"use client";

import type {
  LanguageTicketCount,
  CategoryTicketCount,
} from "@/types/report";

interface TicketVolumeChartProps {
  title: string;
  data: (LanguageTicketCount | CategoryTicketCount)[];
}

export default function TicketVolumeChart({
  title,
  data
}: TicketVolumeChartProps) {
  const maxCount = Math.max(
    ...data.map((item) => item.ticket_count),
    1
  );

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <h2 className="mb-5 text-lg font-semibold text-gray-900">
        {title}
      </h2>

      {data.length === 0 ? (
        <p className="text-sm text-gray-500">
          No ticket data available.
        </p>
      ) : (
        <div className="space-y-5">
          {data.map((item, index) => {
            const label =("language" in item ? item.language : item.category) || "Unknown";

            const percentage =
              (item.ticket_count / maxCount) * 100;

            return (
              <div key={`${label}-${index}`}>
                <div className="mb-2 flex justify-between text-sm">
                  <span className="font-medium text-gray-700">
                    {label}
                  </span>

                  <span className="text-gray-500">
                    {item.ticket_count}
                  </span>
                </div>

                <div className="h-3 w-full rounded-full bg-gray-100">
                  <div
                    className="h-3 rounded-full bg-blue-600"
                    style={{ width: `${percentage}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}