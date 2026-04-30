import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Offline Clinical Triage",
  description: "Local-first triage support for low-resource clinics.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
