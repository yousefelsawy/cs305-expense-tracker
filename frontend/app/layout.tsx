import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Expense Tracker",
  description:
    "Track expenses by category, see monthly totals and six-month trends.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="h-full">
      <body className="min-h-full bg-ink-950 text-slate-100 antialiased">
        {children}
      </body>
    </html>
  );
}
