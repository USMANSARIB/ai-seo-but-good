"use client";

import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { API_BASE_URL } from "@/lib/config";

const API_BASE = API_BASE_URL;

export default function ScanPage() {
    const [scanStatus, setScanStatus] = useState<"idle" | "running" | "complete" | "failed">("idle");
    const [progress, setProgress] = useState(0);
    const [jobId, setJobId] = useState<string | null>(null);
    const [logs, setLogs] = useState<string[]>([]);
    const [orgId, setOrgId] = useState<string | null>(null);
    const [brandInfo, setBrandInfo] = useState<{ name: string, competitors: string[] }>({ name: "Loading...", competitors: [] });
    const [sessionStatus, setSessionStatus] = useState<{ [key: string]: boolean }>({});

    // Polling ref to clear interval
    const pollInterval = useRef<NodeJS.Timeout | null>(null);

    // Load Config & Session Status on Mount
    useEffect(() => {
        // Fetch Config
        fetch(`${API_BASE}/config`)
            .then(res => res.json())
            .then(data => {
                if (data.org_id) {
                    setOrgId(data.org_id);
                    const myBrand = data.brands.find((b: any) => !b.is_competitor)?.name || "Unknown";
                    const comps = data.brands.filter((b: any) => b.is_competitor).map((b: any) => b.name);
                    setBrandInfo({ name: myBrand, competitors: comps });
                } else {
                    setBrandInfo({ name: "Not Configured", competitors: [] });
                }
            })
            .catch(err => {
                console.error("Failed to load config:", err);
                setBrandInfo({ name: "Error Loading Config", competitors: [] });
            });

        // Fetch Session Status
        fetch(`${API_BASE}/sessions/status`)
            .then(res => res.json())
            .then(data => {
                setSessionStatus(data.sessions || {});
            })
            .catch(err => console.error("Failed to load session status:", err));
    }, []);

    // Polling Logic
    useEffect(() => {
        if (scanStatus === "running" && jobId) {
            pollInterval.current = setInterval(() => {
                fetch(`${API_BASE}/scan/${jobId}/status`)
                    .then(res => res.json())
                    .then(data => {
                        // Update Progress
                        const pct = data.total > 0 ? (data.completed / data.total) * 100 : 0;
                        setProgress(pct);

                        // Update Logs
                        if (data.results && data.results.length > 0) {
                            const latest = data.results[data.results.length - 1];
                            setLogs(prev => {
                                const newLog = `[${latest.model}] ${latest.response_preview}`;
                                if (prev[prev.length - 1] !== newLog) {
                                    return [...prev.slice(-4), newLog]; // Keep last 5
                                }
                                return prev;
                            });
                        }

                        // Check Completion
                        if (data.status === "completed") {
                            setScanStatus("complete");
                            setProgress(100);
                            if (pollInterval.current) clearInterval(pollInterval.current);
                        } else if (data.status === "failed") {
                            setScanStatus("failed");
                            if (pollInterval.current) clearInterval(pollInterval.current);
                        }
                    })
                    .catch(err => console.error("Polling error:", err));
            }, 2000);
        }

        return () => {
            if (pollInterval.current) clearInterval(pollInterval.current);
        };
    }, [scanStatus, jobId]);

    const handleStartScan = async () => {
        if (!orgId) {
            alert("Organization not loaded. Please ensure backend is running and seeded.");
            return;
        }

        setScanStatus("running");
        setLogs(["Initiating scan...", "Generating prompts..."]);
        setProgress(0);

        try {
            const res = await fetch(`${API_BASE}/scan/start`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    organization_id: orgId,
                    models: ["chatgpt", "gemini", "perplexity"]
                })
            });
            const data = await res.json();

            if (data.job_id) {
                setJobId(data.job_id);
                setLogs(prev => [...prev, `Job started: ${data.job_id}`, `Queued ${data.prompt_count} prompts...`]);
            } else {
                throw new Error("No job ID returned");
            }
        } catch (err) {
            console.error("Failed to start scan:", err);
            setScanStatus("failed");
            setLogs(prev => [...prev, "Failed to start scan. Check console."]);
        }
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

                    {/* Model Status Indicators */}
                    <div className="grid grid-cols-3 gap-4 mb-8">
                        {["chatgpt", "gemini", "perplexity"].map(model => (
                            <div key={model} className="border border-border bg-surface p-4 flex items-center justify-between">
                                <div className="flex items-center gap-2">
                                    <div className={`w-2 h-2 rounded-full ${sessionStatus[model] ? 'bg-green-500 shadow-[0_0_8px_rgba(34,197,94,0.5)]' : 'bg-red-500'}`} />
                                    <span className="capitalize font-mono text-sm text-text-primary">{model}</span>
                                </div>
                                <span className={`text-xs ${sessionStatus[model] ? 'text-green-500' : 'text-text-secondary'}`}>
                                    {sessionStatus[model] ? 'Ready' : 'Offline'}
                                </span>
                            </div>
                        ))}
                    </div>

                    {/* Scan Control */}
                    <div className="border border-border bg-surface p-8 mb-8">
                        <h2 className="text-lg font-bold text-text-primary mb-4">New Scan</h2>

                        {scanStatus === "idle" && (
                            <div>
                                <p className="text-sm text-text-secondary mb-6">
                                    This will query GPT, Gemini, and Perplexity with buyer-intent prompts.
                                    <br />
                                    <span className="text-yellow-500 text-xs">Note: Ensure backend is running.</span>
                                </p>

                                <div className="grid grid-cols-2 gap-4 mb-6">
                                    <div className="p-4 bg-background border border-border">
                                        <p className="text-xs font-mono text-text-secondary">BRAND</p>
                                        <p className="text-text-primary font-bold">{brandInfo.name}</p>
                                    </div>
                                    <div className="p-4 bg-background border border-border">
                                        <p className="text-xs font-mono text-text-secondary">COMPETITORS</p>
                                        <p className="text-text-primary font-bold">{brandInfo.competitors.join(", ")}</p>
                                    </div>
                                </div>

                                <button
                                    onClick={handleStartScan}
                                    disabled={!orgId}
                                    className="bg-text-primary text-background px-6 py-3 text-sm font-bold hover:bg-white transition-colors disabled:opacity-50"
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

                                <p className="text-sm text-text-secondary mb-4">
                                    {progress.toFixed(0)}% complete
                                </p>

                                {/* Live Logs */}
                                <div className="bg-black/50 p-4 border border-border font-mono text-xs text-text-secondary h-32 overflow-y-auto">
                                    {logs.map((log, i) => (
                                        <div key={i} className="mb-1">{log}</div>
                                    ))}
                                    <div className="animate-pulse">_</div>
                                </div>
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
                                    Analysis finished. Check the dashboard for updated metrics.
                                </p>

                                <div className="flex gap-4">
                                    <Link
                                        href="/dashboard"
                                        className="bg-text-primary text-background px-6 py-3 text-sm font-bold hover:bg-white transition-colors inline-block"
                                    >
                                        View Dashboard →
                                    </Link>
                                    <button
                                        onClick={() => setScanStatus("idle")}
                                        className="border border-border text-text-primary px-6 py-3 text-sm font-bold hover:bg-white/5 transition-colors"
                                    >
                                        Run New Scan
                                    </button>
                                </div>
                            </div>
                        )}

                        {scanStatus === "failed" && (
                            <div>
                                <div className="flex items-center gap-4 mb-4">
                                    <div className="w-8 h-8 bg-red-500/10 border border-red-500/30 flex items-center justify-center text-red-500">
                                        ⚠
                                    </div>
                                    <span className="text-text-primary font-bold">Scan Failed</span>
                                </div>
                                <p className="text-sm text-text-secondary mb-6">
                                    Something went wrong. Check the backend logs.
                                </p>
                                <button
                                    onClick={() => setScanStatus("idle")}
                                    className="border border-border text-text-primary px-6 py-3 text-sm font-bold hover:bg-white/5 transition-colors"
                                >
                                    Try Again
                                </button>
                            </div>
                        )}
                    </div>

                    {/* Recent Scans */}
                    <div className="border border-border bg-surface p-6">
                        <h3 className="text-lg font-bold text-text-primary mb-4">Recent Scans</h3>
                        <p className="text-sm text-text-secondary italic">History integration coming in Phase 3.</p>
                    </div>
                </div>
            </div>

            <Footer />
        </div>
    );
}
