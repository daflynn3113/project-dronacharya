import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Project Dronacharya | Global Tuition-Free K-12, University & IKS Campus",
  description:
    "Education as a fundamental human right. 100% tuition-free K-12 by country, Undergraduate/Graduate degrees, Sanskrit, 4 Vedas, Upanishads, Vedic Maths & AI Tutoring for all ages.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" dir="ltr">
      <head>
        <link
          href="https://googleapis.com"
          rel="stylesheet"
        />
      </head>
      <body className="bg-slate-950 text-slate-100 antialiased font-sans">
        {children}
      </body>
    </html>
  );
}
