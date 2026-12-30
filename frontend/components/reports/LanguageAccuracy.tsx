import type { LanguageAccuracyReport } from "@/types/report";

interface Props {
    report: LanguageAccuracyReport;
}

export default function LanguageAccuracy({ report }: Props) {
    return (
        <section className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm sm:p-6">
            <div className="mb-4">
                <h2 className="text-lg font-semibold text-gray-900 sm:text-xl">
                    Language Detection Accuracy
                </h2>

                <p className="mt-1 text-sm text-gray-500">
                    Accuracy based on agent-reviewed language predictions.
                </p>
            </div>

            <div className="overflow-x-auto">
                <table className="w-full min-w-[550px] text-left text-sm">
                    <thead className="border-b bg-gray-50 text-gray-600">
                        <tr>
                            <th className="px-4 py-3">Language</th>
                            <th className="px-4 py-3">Evaluated</th>
                            <th className="px-4 py-3">Correct</th>
                            <th className="px-4 py-3">Incorrect</th>
                            <th className="px-4 py-3">Accuracy</th>
                        </tr>
                    </thead>

                    <tbody>
                        {report.by_language.map((item) => (
                            <tr
                                key={item.language}
                                className="border-b last:border-0"
                            >
                                <td className="px-4 py-3 font-medium capitalize text-gray-900">
                                    {item.language}
                                </td>

                                <td className="px-4 py-3 text-gray-600">
                                    {item.total_evaluated}
                                </td>

                                <td className="px-4 py-3 text-green-600">
                                    {item.correct_predictions}
                                </td>

                                <td className="px-4 py-3 text-red-600">
                                    {item.incorrect_predictions}
                                </td>

                                <td className="px-4 py-3 font-semibold text-gray-900">
                                    {item.accuracy_percentage !== null
                                        ? `${item.accuracy_percentage}%`
                                        : "Not available"}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </section>
    );
}