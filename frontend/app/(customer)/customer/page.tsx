
import Link from "next/link";

const actions = [
  {
    title: "Submit a Ticket",
    description:
      "Having an issue? Tell us what's wrong and our support team will help you resolve it.",
    button: "Create a Ticket",
    href: "/submit-ticket",
    icon: "✉",
    iconStyle: "bg-blue-100 text-blue-700",
    accent: "group-hover:text-blue-700",
  },
  {
    title: "Track a Ticket",
    description:
      "Already submitted a request? Check its current status and view the latest updates.",
    button: "Track Your Ticket",
    href: "/track-ticket",
    icon: "⌕",
    iconStyle: "bg-emerald-100 text-emerald-700",
    accent: "group-hover:text-emerald-700",
  },
  {
    title: "My Tickets",
    description:
      "View your previously submitted requests and follow their progress in one place.",
    button: "View My Tickets",
    href: "/my-tickets",
    icon: "▤",
    iconStyle: "bg-violet-100 text-violet-700",
    accent: "group-hover:text-violet-700",
  },
];

const steps = [
  {
    number: "01",
    title: "Submit your issue",
    description: "Describe your problem using your preferred language.",
  },
  {
    number: "02",
    title: "We process your request",
    description:
      "Our intelligent system analyzes and routes your ticket to the appropriate team.",
  },
  {
    number: "03",
    title: "Get support",
    description:
      "Track your ticket and receive updates from our support team.",
  },
];

export default function CustomerPortalPage() {
  return (
    <main className="flex min-h-screen flex-col bg-slate-50 text-slate-900">
      {/* Navigation Bar */}
      <nav className="relative z-10 border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
          <Link
            href="/"
            className="text-lg font-bold tracking-tight text-slate-900 sm:text-xl"
          >
            Multilingual <span className="text-blue-600">Helpdesk</span>
          </Link>

          <Link
            href="/dashboard"
            className="inline-flex items-center justify-center rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 sm:px-5"
          >
            Staff Portal →
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-white">
        <div className="pointer-events-none absolute -right-20 -top-24 h-72 w-72 rounded-full bg-blue-100/60 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-32 -left-20 h-72 w-72 rounded-full bg-indigo-100/60 blur-3xl" />

        <div className="relative mx-auto max-w-7xl px-4 py-16 text-center sm:px-6 sm:py-20 lg:px-8 lg:py-24">
          <span className="inline-flex items-center gap-2 rounded-full border border-blue-100 bg-blue-50 px-4 py-2 text-xs font-semibold text-blue-700 sm:text-sm">
            <span className="h-2 w-2 rounded-full bg-blue-600" />
            We're here to help
          </span>

          <h1 className="mx-auto mt-6 max-w-3xl text-3xl font-extrabold tracking-tight text-slate-900 sm:text-4xl md:text-5xl lg:text-6xl">
            How can we help you{" "}
            <span className="text-blue-600">today?</span>
          </h1>

          <p className="mx-auto mt-5 max-w-2xl text-sm leading-7 text-slate-500 sm:text-base sm:leading-8">
            Get the support you need, whenever you need it.
            Submit a request, track its progress, and stay
            updated with our multilingual support team.
          </p>

          <div className="mt-8 flex flex-col items-stretch justify-center gap-3 sm:flex-row sm:items-center">
            <Link
              href="/submit-ticket"
              className="inline-flex items-center justify-center rounded-xl bg-blue-600 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2"
            >
              Submit a Ticket →
            </Link>

            <Link
              href="/track-ticket"
              className="inline-flex items-center justify-center rounded-xl border border-slate-200 bg-white px-6 py-3 text-sm font-semibold text-slate-700 transition hover:border-blue-300 hover:bg-blue-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2"
            >
              Track Existing Ticket
            </Link>
          </div>
        </div>
      </section>

      {/* Support Options */}
      <section className="mx-auto w-full max-w-7xl px-4 py-12 sm:px-6 sm:py-16 lg:px-8">
        <div className="mb-8 text-center sm:mb-10">
          <h2 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            How can we assist you?
          </h2>

          <p className="mt-3 text-sm leading-6 text-slate-500 sm:text-base">
            Choose an option below to get started.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {actions.map((action) => (
            <Link
              key={action.title}
              href={action.href}
              className="group flex min-w-0 flex-col rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition duration-200 hover:-translate-y-1 hover:border-blue-200 hover:shadow-xl focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 sm:p-7"
            >
              <div
                className={`flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl text-3xl font-medium ${action.iconStyle}`}
              >
                {action.icon}
              </div>

              <h3
                className={`mt-6 text-xl font-bold text-slate-900 transition ${action.accent}`}
              >
                {action.title}
              </h3>

              <p className="mt-3 flex-1 text-sm leading-7 text-slate-500">
                {action.description}
              </p>

              <div className="mt-6 flex items-center justify-between border-t border-slate-100 pt-5">
                <span className="text-sm font-semibold text-blue-600">
                  {action.button}
                </span>

                <span
                  aria-hidden="true"
                  className="text-lg text-blue-600 transition-transform group-hover:translate-x-1"
                >
                  →
                </span>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section className="border-y border-slate-200 bg-white">
        <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 sm:py-16 lg:px-8">
          <div className="text-center">
            <h2 className="text-2xl font-bold text-slate-900 sm:text-3xl">
              Simple support in three steps
            </h2>

            <p className="mt-3 text-sm text-slate-500 sm:text-base">
              Getting help has never been easier.
            </p>
          </div>

          <div className="mt-10 grid grid-cols-1 gap-8 sm:grid-cols-3 sm:gap-6">
            {steps.map((step) => (
              <div key={step.number} className="text-center">
                <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-blue-50 text-sm font-bold text-blue-700">
                  {step.number}
                </div>

                <h3 className="mt-4 font-bold text-slate-900">
                  {step.title}
                </h3>

                <p className="mx-auto mt-2 max-w-xs text-sm leading-6 text-slate-500">
                  {step.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="mt-auto bg-slate-900">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-3 px-4 py-7 text-center sm:flex-row sm:px-6 sm:text-left lg:px-8">
          <div>
            <p className="font-semibold text-white">
              Multilingual Helpdesk
            </p>

            <p className="mt-1 text-xs text-slate-400">
              Making customer support simpler and smarter.
            </p>
          </div>

          <p className="text-xs text-slate-400">
            © {new Date().getFullYear()} Multilingual Helpdesk. All rights reserved.
          </p>
        </div>
      </footer>
    </main>
  );
}
