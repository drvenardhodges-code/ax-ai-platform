import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AX — Your AI, without the limits",
  description: "One intelligent workspace for thinking, creating, researching and building."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en" suppressHydrationWarning><body>{children}</body></html>;
}