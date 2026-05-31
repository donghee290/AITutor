import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "AI Tutor",
  description: "NextJS + FastAPI RAG Tutor",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ko" className="dark">
      <body className={`${inter.className} bg-slate-900 text-slate-100 min-h-screen flex flex-col outline-none`}>
        <main className="flex-1 flex flex-col bg-slate-900 relative">
          {children}
        </main>
      </body>
    </html>
  );
}
