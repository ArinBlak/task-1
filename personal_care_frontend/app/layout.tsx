import type { Metadata } from "next";
import { Inter, Outfit } from "next/font/google";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const outfit = Outfit({
  subsets: ["latin"],
  variable: "--font-outfit",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Lumina AI | Premium Skincare Intelligence",
  description: "Advanced skincare diagnostics and product intelligence powered by AI.",
  viewport: "width=device-width, initial-scale=1, maximum-scale=1",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`${inter.variable} ${outfit.variable}`}>
      <body className="min-h-screen relative overflow-hidden font-sans">
        {/* The Premium Backdrop */}
        <div className="mesh-background" />
        
        {/* Main Content */}
        <div className="relative z-10 h-screen w-full">
          {children}
        </div>
      </body>
    </html>
  );
}
