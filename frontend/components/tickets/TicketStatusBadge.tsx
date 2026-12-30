interface TicketStatusBadgeProps {
  status: string;
}

const statusStyles: Record<string, string> = {
  open: "bg-blue-100 text-blue-700",
  in_progress: "bg-yellow-100 text-yellow-700",
  resolved: "bg-green-100 text-green-700",
  closed: "bg-gray-100 text-gray-700",
};

export default function TicketStatusBadge({
  status,
}: TicketStatusBadgeProps) {
  const styles =
    statusStyles[status] ?? "bg-gray-100 text-gray-700";

  const label = status.replace("_", " ");

  return (
    <span
      className={`rounded-full px-3 py-1 text-xs font-medium capitalize ${styles}`}
    >
      {label}
    </span>
  );
}