"use client";

import { useState } from "react";
import Link from "next/link";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";

export default function ScanPage() {
    const [scanStatus, setScanStatus] = useState<"idle" | "running" | "complete">("idle");
    const [progress, setProgress] = useState(0);

    const handleStartScan = () => {
        setScanStatus("running");

        // Simulate progress
        let p = 0;
        const interval = setInterval(() => {
            p += Math.random() * 5;
            if (p >= 100) {
                p = 100;
                setScanStatus("complete");
                clearInterval(interval);
            }
            setProgress(Math.min(p, 100));
        }, 500);
    };

    return (
        <div className="min-h-screen bg-background text-foreground">
            <Navbar />

            <div className="pt-24 pb-12 px-6">
                <div className="max-w-4xl mx-auto">
                    <div className="flex items-center justify-between mb-8">
                        <div>
                            <h1 className="text-2xl font-bold text-text-primary">Scan Management</h1>
                            <p className="text-sm text-text-secondary mt-1">Run and monitor AI visibility scans</p>
                        </div>
                        <Link
                            href="/dashboard"
                            className="text-sm text-text-secondary hover:text-text-primary transition-colors"
                        >
                            ← Back to Dashboard
                        </Link>
                    </div>

                    {/* Scan Control */}
                    <div className="border border-border bg-surface p-8 mb-8">
                        <h2 className="text-lg font-bold text-text-primary mb-4">New Scan</h2>

                        {scanStatus === "idle" && (
                            <div>
                                <p className="text-sm text-text-secondary mb-6">
                                    This will query GPT, Gemini, and Perplexity with ~150 buyer-intent prompts.
                                    Estimated time: 1-3 hours.
                                </p>

                                <div className="grid grid-cols-2 gap-4 mb-6">
                                    <div className="p-4 bg-background border border-border">
                                        <p className="text-xs font-mono text-text-secondary">BRAND</p>
                                        <p className="text-text-primary font-bold">HubSpot</p>
                                    </div>
                                    <div className="p-4 bg-background border border-border">
                                        <p className="text-xs font-mono text-text-secondary">COMPETITORS</p>
                                        <p className="text-text-primary font-bold">Salesforce, Zoho, Pipedrive</p>
                                    </div>
                                </div>

                                <button
                                    onClick={handleStartScan}
                                    className="bg-text-primary text-background px-6 py-3 text-sm font-bold hover:bg-white transition-colors"
                                >
                                    Start Scan →
                                </button>
                            </div>
                        )}

                        {scanStatus === "running" && (
                            <div>
                                <div className="flex items-center gap-4 mb-4">
                                    <div className="w-4 h-4 border-2 border-text-primary border-t-transparent rounded-full animate-spin" />
                                    <span className="text-text-primary font-bold">Scan in Progress</span>
                                </div>

                                <div className="w-full bg-background border border-border h-4 mb-4">
                                    <div
                                        className="h-full bg-text-primary transition-all duration-500"
                                        style={{ width: `${progress}%` }}
                                    />
                                </div>

                                <p className="text-sm text-text-secondary">
                                    {progress.toFixed(0)}% complete • Querying AI models...
                                </p>
                            </div>
                        )}

                        {scanStatus === "complete" && (
                            <div>
                                <div className="flex items-center gap-4 mb-4">
                                    <div className="w-8 h-8 bg-green-500/10 border border-green-500/30 flex items-center justify-center text-green-500">
                                        ✓
                                    </div>
                                    <span className="text-text-primary font-bold">Scan Complete</span>
                                </div>

                                <p className="text-sm text-text-secondary mb-6">
                                    156 prompts analyzed across 3 AI models.
                                </p>

                                <Link
                                    href="/dashboard"
                                    className="bg-text-primary text-background px-6 py-3 text-sm font-bold hover:bg-white transition-colors inline-block"
                                >
                                    View Results →
                                </Link>
                            </div>
                        )}
                    </div>

                    {/* Recent Scans */}
                    <div className="border border-border bg-surface p-6">
                        <h3 className="text-lg font-bold text-text-primary mb-4">Recent Scans</h3>

                        <table className="w-full text-sm">
                            <thead>
                                <tr className="border-b border-border text-left">
                                    <th className="pb-3 font-mono text-xs text-text-secondary">DATE</th>
                                    <th className="pb-3 font-mono text-xs text-text-secondary">PROMPTS</th>
                                    <th className="pb-3 font-mono text-xs text-text-secondary">YOUR SOM</th>
                                    <th className="pb-3 font-mono text-xs text-text-secondary">STATUS</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr className="border-b border-border">
                                    <td className="py-3 text-text-primary">Jan 4, 2026 • 18:30</td>
                                    <td className="py-3 text-text-secondary">156</td>
                                    <td className="py-3 text-text-primary font-bold">42%</td>
                                    <td className="py-3">
                                        <span className="px-2 py-1 bg-green-500/10 text-green-500 text-xs">COMPLETE</span>
                                    </td>
                                </tr>
                                <tr className="border-b border-border">
                                    <td className="py-3 text-text-primary">Jan 3, 2026 • 14:15</td>
                                    <td className="py-3 text-text-secondary">148</td>
                                    <td className="py-3 text-text-primary font-bold">38%</td>
                                    <td className="py-3">
                                        <span className="px-2 py-1 bg-green-500/10 text-green-500 text-xs">COMPLETE</span>
                                    </td>
                                </tr>
                                <tr className="border-b border-border">
                                    <td className="py-3 text-text-primary">Jan 2, 2026 • 09:45</td>
                                    <td className="py-3 text-text-secondary">152</td>
                                    <td className="py-3 text-text-primary font-bold">35%</td>
                                    <td className="py-3">
                                        <span className="px-2 py-1 bg-green-500/10 text-green-500 text-xs">COMPLETE</span>
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>

            <Footer />
        </div>
    );
}
