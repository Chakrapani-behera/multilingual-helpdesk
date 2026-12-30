"use client";

import { useEffect, useState } from "react";

import { apiRequest } from "@/lib/api";

import type {
  TicketVolume,
  RoutingAccuracyReport,
  ResponseTimeReport,
  LanguageAccuracyReport,
} from "@/types/report";

import TicketVolumeChart from "@/components/reports/TicketVolumeChart";
import RoutingAccuracy from "@/components/reports/RoutingAccuracy";
import ResponseTimes from "@/components/reports/ResponseTimes";
import LanguageAccuracy from "@/components/reports/LanguageAccuracy";

export default function ReportsPage() {
  const [ticketVolume, setTicketVolume] =
    useState<TicketVolume | null>(null);

  const [routingAccuracy, setRoutingAccuracy] =
    useState<RoutingAccuracyReport | null>(null);

  const [responseTimes, setResponseTimes] =
    useState<ResponseTimeReport | null>(null);

  const [languageAccuracy, setLanguageAccuracy] =
    useState<LanguageAccuracyReport | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchReports() {
      try {
        setLoading(true);
        setError("");

        const [
          volumeData,
          accuracyData,
          responseTimeData,
          languageAccuracyData,
        ] = await Promise.all([
          apiRequest<TicketVolume>("/api/reports/ticket-volume"),
          apiRequest<RoutingAccuracyReport>("/api/reports/routing-accuracy"),
          apiRequest<ResponseTimeReport>("/api/reports/response-times"),
          apiRequest<LanguageAccuracyReport>("/api/reports/language-accuracy"),
        ]);

        setTicketVolume(volumeData);
        setRoutingAccuracy(accuracyData);
        setResponseTimes(responseTimeData);
        setLanguageAccuracy(languageAccuracyData);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Something went wrong"
        );
      } finally {
        setLoading(false);
      }
    }

    fetchReports();
  }, []);

  if (loading) {
    return (
      <div className="p-4 text-center text-sm text-gray-500 sm:p-8 sm:text-base">
        Loading reports...
      </div>
    );
  }

  if (error) {
    return (
      <div className="wrap-break-word p-4 text-center text-sm text-red-600 sm:p-8 sm:text-base">
        {error}
      </div>
    );
  }

  return (
    <main className="min-h-screen bg-gray-50 p-4 sm:p-6 md:p-8">
      <div className="mx-auto max-w-7xl space-y-6 sm:space-y-8">

        <div>
          <h1 className="text-xl font-bold text-gray-900 sm:text-2xl">
            Reports Dashboard
          </h1>

          <p className="mt-1 text-sm text-gray-500">
            Monitor ticket volume, routing accuracy, language accuracy,
            and response times.
          </p>
        </div>

        {ticketVolume && (
          <section>
            <h2 className="mb-3 text-lg font-semibold text-gray-900 sm:mb-4 sm:text-xl">
              Ticket Volume
            </h2>

            <div className="grid grid-cols-1 gap-4 sm:gap-6 lg:grid-cols-2 *:min-w-0">
              <TicketVolumeChart
                title="Tickets by Language"
                data={ticketVolume.by_language}
              />

              <TicketVolumeChart
                title="Tickets by Category"
                data={ticketVolume.by_category}
              />
            </div>
          </section>
        )}

        {routingAccuracy && (
          <RoutingAccuracy report={routingAccuracy} />
        )}

        {languageAccuracy && (
          <LanguageAccuracy report={languageAccuracy} />
        )}

        {responseTimes && (
          <ResponseTimes report={responseTimes} />
        )}

      </div>
    </main>
  );
}