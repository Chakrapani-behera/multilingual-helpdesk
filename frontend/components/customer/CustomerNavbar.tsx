import Link from "next/link";

const navigation = [
  { label: "Home", href: "/customer" },
  { label: "Submit Ticket", href: "/submit-ticket" },
  { label: "Track Ticket", href: "/track-ticket" },
  { label: "My Tickets", href: "/my-tickets" },
];

export default function CustomerNavbar() {
  return (
    <header className="sticky top-0 z-50 border-b border-slate-200 bg-white/95 backdrop-blur">
      <nav className="mx-auto flex max-w-7xl flex-col gap-2 px-3 py-2 sm:flex-row sm:items-center sm:justify-between sm:gap-4 sm:px-6 sm:py-3 lg:px-8">

        <Link href="/customer" className="flex shrink-0 items-center gap-2 sm:gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-blue-600 text-lg font-bold text-white sm:h-10 sm:w-10 sm:text-xl">
            H
          </div>

          <div>
            <p className="text-sm font-bold text-slate-900 sm:text-base">Helpdesk</p>
            <p className="text-xs text-slate-500">Customer Portal</p>
          </div>
        </Link>

        <div className="grid w-full min-w-0 grid-cols-4 items-center gap-1 sm:flex sm:w-auto sm:gap-2">
          {navigation.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="rounded-lg px-1 py-2 text-center text-xs font-medium text-slate-600 transition hover:bg-blue-50 hover:text-blue-700 sm:shrink-0 sm:px-3 sm:text-sm"
            >
              {item.label}
            </Link>
          ))}
        </div>

      </nav>
    </header>
  );
}