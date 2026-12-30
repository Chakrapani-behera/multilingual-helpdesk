interface TicketPaginationProps {
  skip: number;
  pageSize: number;
  currentCount: number;
  loading: boolean;
  onPrevious: () => void;
  onNext: () => void;
}

export default function TicketPagination({
  skip,
  pageSize,
  currentCount,
  loading,
  onPrevious,
  onNext,
}: TicketPaginationProps) {
  const currentPage = Math.floor(skip / pageSize) + 1;

  return (
    <div className="flex items-center justify-between border-t border-gray-100 bg-white px-5 py-4">
      <div className="text-sm text-gray-600">
        Page {currentPage} · Showing {currentCount} tickets
      </div>

      <div className="flex gap-3">
        <button
          onClick={onPrevious}
          disabled={skip === 0 || loading}
          className="rounded-lg border border-gray-300 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Previous
        </button>

        <button
          onClick={onNext}
          disabled={currentCount < pageSize || loading}
          className="rounded-lg border border-gray-300 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Next
        </button>
      </div>
    </div>
  );
}