"use client";

import { useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";

import { AuthProvider, useAuth } from "@/components/auth-provider";
import { apiRequest } from "@/lib/api";

const navigation = [
  { name: "Dashboard", href: "/dashboard", roles: ["admin", "agent"] },
  { name: "Tickets", href: "/tickets", roles: ["admin", "agent"] },
  { name: "Reports", href: "/reports", roles: ["admin", "agent"] },
  { name: "Agents", href: "/agents", roles: ["admin"] },
  { name: "Routing Rules", href: "/routing-rules", roles: ["admin"] },
  { name: "Model Settings", href: "/model-settings", roles: ["admin"] },
];

const adminOnlyRoutes = [
  "/agents",
  "/routing-rules",
  "/model-settings",
];

function WorkspaceGuard({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  const isAdminOnlyRoute = adminOnlyRoutes.some(
    (route) => pathname === route || pathname.startsWith(`${route}/`)
  );

  const isUnauthorized = user?.role !== "admin" && isAdminOnlyRoute;

  useEffect(() => {
    if (!loading && !user) {
      router.replace("/login");
    }
  }, [user, loading, router]);

  async function handleLogout() {
    try {
      await apiRequest("/api/auth/logout", {
        method: "POST",
      });
    } catch (error) {
      console.error("Logout failed:", error);
    } finally {
      router.replace("/login");
    }
  }

  if (loading || !user) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-50 px-4">
        <div className="flex items-center gap-3 rounded-xl bg-white px-6 py-5 shadow-sm">
          <div className="h-5 w-5 animate-spin rounded-full border-2 border-blue-600 border-t-transparent" />
          <p className="text-sm font-medium text-slate-600">
            Checking your session...
          </p>
        </div>
      </main>
    );
  }

  if (isUnauthorized) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-50 px-4">
        <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-red-100 text-2xl font-bold text-red-600">
            !
          </div>

          <h1 className="mt-5 text-2xl font-bold text-slate-900">
            Access Denied
          </h1>

          <p className="mt-3 text-sm leading-6 text-slate-600">
            You don't have permission to access this page.
            This section is available only to administrators.
          </p>

          <p className="mt-2 text-sm text-slate-500">
            Your current role:{" "}
            <span className="font-semibold capitalize">{user.role}</span>
          </p>

          <button
            onClick={() => router.push("/dashboard")}
            className="mt-6 w-full rounded-lg bg-blue-600 px-4 py-3 text-sm font-semibold text-white hover:bg-blue-700"
          >
            Return to Dashboard
          </button>
        </div>
      </main>
    );
  }

  const visibleNavigation = navigation.filter((item) =>
    item.roles.includes(user.role)
  );

  const initials = user.name
    .split(" ")
    .map((part) => part[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="sticky top-0 z-50 border-b border-slate-200 bg-white">
        <div className="mx-auto max-w-[1600px] px-4 sm:px-6">

          {/* Top section */}
          <div className="flex min-h-18 items-center justify-between gap-3">

            {/* Brand */}
            <Link
              href="/dashboard"
              className="flex min-w-0 shrink-0 items-center gap-2 sm:gap-3"
            >
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-blue-600 text-lg font-bold text-white shadow-sm sm:h-10 sm:w-10">
                M
              </div>

              <div className="min-w-0">
                <h1 className="truncate text-sm font-bold tracking-tight text-slate-900 sm:text-base">
                  Multilingual Helpdesk
                </h1>
                <p className="text-[11px] text-slate-500 sm:text-xs">
                  Support Workspace
                </p>
              </div>
            </Link>

            {/* User Profile and Logout */}
            <div className="flex shrink-0 items-center gap-2 sm:gap-3 sm:border-l sm:border-slate-200 sm:pl-5">
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-blue-100 text-sm font-bold text-blue-700 sm:h-10 sm:w-10">
                {initials}
              </div>

              <div className="hidden text-left sm:block">
                <p className="max-w-32.5 truncate text-sm font-semibold text-slate-900">
                  {user.name}
                </p>
                <p className="text-xs capitalize text-slate-500">
                  {user.role}
                </p>
              </div>

              <button
                onClick={handleLogout}
                className="rounded-lg border border-slate-200 px-2.5 py-2 text-xs font-semibold text-slate-600 transition hover:border-red-200 hover:bg-red-50 hover:text-red-600 sm:px-3 sm:text-sm"
              >
                Logout
              </button>
            </div>
          </div>

          {/* Navigation */}
          <nav className="-mx-4 flex items-center gap-1 overflow-x-auto border-t border-slate-100 px-4 py-2 sm:-mx-6 sm:px-6 lg:mx-0 lg:justify-center lg:overflow-visible lg:border-t-0 lg:py-0 lg:pb-3">
            {visibleNavigation.map((item) => {
              const isActive =
                pathname === item.href ||
                pathname.startsWith(`${item.href}/`);

              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`shrink-0 whitespace-nowrap rounded-lg px-3 py-2 text-xs font-medium transition sm:text-sm ${
                    isActive
                      ? "bg-blue-50 text-blue-700"
                      : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                  }`}
                >
                  {item.name}
                </Link>
              );
            })}
          </nav>
        </div>
      </header>

      {/* Page Content */}
      {children}
    </div>
  );
}

export default function WorkspaceLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <AuthProvider>
      <WorkspaceGuard>{children}</WorkspaceGuard>
    </AuthProvider>
  );
}