"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import SoMChart from "@/components/dashboard/SoMChart";
import CompetitorTable from "@/components/dashboard/CompetitorTable";
import PersonaRadar from "@/components/dashboard/PersonaRadar";
import FactCheckFeed from "@/components/dashboard/FactCheckFeed";
import SemanticPerceptualMap from "@/components/dashboard/SemanticMap";
import InvisibleOpponents from "@/components/dashboard/InvisibleOpponents";
import ActionCenterBoard from "@/components/dashboard/ActionCenterBoard";
import AIConversionFunnel from "@/components/dashboard/AIConversionFunnel";
import CitabilityAudit from "@/components/dashboard/CitabilityAudit";
import SocialTrustMonitor from "@/components/dashboard/SocialTrustMonitor";
import CitationHeatmapModal from "@/components/dashboard/CitationHeatmapModal";
import { API_BASE_URL } from "@/lib/config";

interface DashboardData {
    share_of_model: { model: string; value: number }[];
    competitor_ranking: { name: string; som: number; trend: number }[];
    your_som?: number;
    your_brand?: string;
    top_insights?: { type: string; description: string; action: string }[];
    prompt_performance?: { prompt: string; gpt: any; gemini: any; perplexity: any; status: string }[];
    status?: "empty" | "processing" | "ready";
    message?: string;
    last_scan?: string;
    top_model?: string;
    // V8 Metrics
    confidence_interval?: { lower: number; upper: number };
    stability_score?: number;
    cpi?: number;
    trend?: "increasing" | "stable" | "decreasing";
}

export default function DashboardPage() {
    const [data, setData] = useState<DashboardData | null>(null);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState<"overview" | "insights" | "prompts" | "actions" | "content">("overview");
    const [heatmapOpen, setHeatmapOpen] = useState(false);
    const [selectedPrompt, setSelectedPrompt] = useState<{ prompt: string; model: string } | null>(null);

    useEffect(() => {
        fetch(`${API_BASE_URL}/dashboard/stats`)
            .then((res) => res.json())
            .then((d) => {
                setData(d);
                setLoading(false);
            })
            .catch((e) => {
                console.error(e);
                setLoading(false);
            });
    }, []);

    if (loading) {
        return (
            <div className="min-h-screen bg-background flex items-center justify-center">
                <div className="p-8 font-mono text-text-secondary">LOADING INTELLIGENCE...</div>
            </div>
        );
    }

    // Empty State
    if (data?.status === "empty") {
        return (
            <div className="min-h-screen bg-background text-foreground flex flex-col">
                <Navbar />
                <div className="flex-1 flex flex-col items-center justify-center p-6 text-center">
                    <div className="w-16 h-16 bg-surface border border-border flex items-center justify-center mb-6 text-2xl">
                        📊
                    </div>
                    <h1 className="text-2xl font-bold text-text-primary mb-2">
                        {data?.your_brand && data.your_brand !== "Your Brand"
                            ? `${data.your_brand} Intelligence`
                            : "No Intelligence Data Yet"}
                    </h1>
                    <p className="text-text-secondary max-w-md mb-8">
                        We haven't scanned your brand visibility yet. Run your first scan to generate real-time Share of Model insights.
                    </p>
                    <Link
                        href="/scan"
                        className="bg-text-primary text-background px-6 py-3 text-sm font-bold hover:bg-white transition-colors"
                    >
                        Start First Scan →
                    </Link>
                </div>
                <Footer />
            </div>
        );
    }

    // Processing State
    if (data?.status === "processing") {
        return (
            <div className="min-h-screen bg-background text-foreground flex flex-col">
                <Navbar />
                <div className="flex-1 flex flex-col items-center justify-center p-6 text-center">
                    <div className="w-16 h-16 bg-surface border border-border flex items-center justify-center mb-6 animate-pulse">
                        ⏳
                    </div>
                    <h1 className="text-2xl font-bold text-text-primary mb-2">Analyzing Visibility...</h1>
                    <p className="text-text-secondary max-w-md mb-8">
                        {data.message || "We are processing your latest scan results. This might take a few moments."}
                    </p>
                    <Link
                        href="/scan"
                        className="border border-border text-text-primary px-6 py-3 text-sm font-bold hover:bg-surface transition-colors"
                    >
                        View Scan Progress
                    </Link>
                </div>
                <Footer />
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-background text-foreground">
            <Navbar />

            <div className="pt-24 pb-12 px-6">
                <div className="max-w-7xl mx-auto">
                    {/* Header */}
                    <div className="flex flex-col md:flex-row md:items-center justify-between mb-8">
                        <div>
                            <h1 className="text-2xl font-bold text-text-primary">ModelScope AI / Dashboard</h1>
                            <p className="text-sm text-text-secondary mt-1">Share of Model Intelligence (V8.2)</p>
                        </div>
                        <div className="flex items-center gap-4 mt-4 md:mt-0">
                            <Link
                                href="/scan"
                                className="bg-text-primary text-background px-4 py-2 text-sm font-bold hover:bg-white transition-colors"
                            >
                                New Scan
                            </Link>
                            <Link
                                href="/settings"
                                className="border border-border text-text-secondary px-4 py-2 text-sm hover:bg-surface transition-colors"
                            >
                                Settings
                            </Link>
                        </div>
                    </div>

                    {/* Tabs */}
                    <div className="flex border-b border-border mb-8 overflow-x-auto">
                        <button
                            onClick={() => setActiveTab("overview")}
                            className={`px-6 py-3 text-sm font-bold transition-colors whitespace-nowrap ${activeTab === "overview"
                                ? "text-text-primary border-b-2 border-text-primary"
                                : "text-text-secondary hover:text-text-primary"
                                }`}
                        >
                            Overview
                        </button>
                        <button
                            onClick={() => setActiveTab("insights")}
                            className={`px-6 py-3 text-sm font-bold transition-colors whitespace-nowrap ${activeTab === "insights"
                                ? "text-text-primary border-b-2 border-text-primary"
                                : "text-text-secondary hover:text-text-primary"
                                }`}
                        >
                            Why We Lose
                        </button>
                        <button
                            onClick={() => setActiveTab("prompts")}
                            className={`px-6 py-3 text-sm font-bold transition-colors whitespace-nowrap ${activeTab === "prompts"
                                ? "text-text-primary border-b-2 border-text-primary"
                                : "text-text-secondary hover:text-text-primary"
                                }`}
                        >
                            Prompt Coverage
                        </button>
                        <button
                            onClick={() => setActiveTab("actions")}
                            className={`px-6 py-3 text-sm font-bold transition-colors whitespace-nowrap ${activeTab === "actions"
                                ? "text-text-primary border-b-2 border-text-primary"
                                : "text-text-secondary hover:text-text-primary"
                                }`}
                        >
                            Action Center
                        </button>
                        <button
                            onClick={() => setActiveTab("content")}
                            className={`px-6 py-3 text-sm font-bold transition-colors whitespace-nowrap ${activeTab === "content"
                                ? "text-text-primary border-b-2 border-text-primary"
                                : "text-text-secondary hover:text-text-primary"
                                }`}
                        >
                            Content & Trust
                        </button>
                    </div>

                    {/* Overview Tab */}
                    {activeTab === "overview" && (
                        <>
                            {/* KPI Cards (V8 Upgraded) */}
                            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
                                <div className="border border-border bg-surface p-5 relative overflow-hidden">
                                    {/* SoM Card */}
                                    <p className="text-xs font-mono text-text-secondary mb-2">PROBABILISTIC SOM</p>
                                    <div className="flex items-baseline gap-2">
                                        <p className="text-4xl font-bold text-text-primary">
                                            {data?.your_som ?? 0}%
                                        </p>
                                        {data?.confidence_interval && (
                                            <span className="text-xs text-text-secondary bg-background px-1 border border-border">
                                                ±{((data.confidence_interval.upper - data.confidence_interval.lower) / 2).toFixed(1)}%
                                            </span>
                                        )}
                                    </div>
                                    <p className={`text-xs mt-2 ${data?.trend === 'increasing' ? 'text-green-500' : data?.trend === 'decreasing' ? 'text-red-500' : 'text-text-secondary'}`}>
                                        {data?.trend === 'increasing' ? '↑ Increasing Trend' : data?.trend === 'decreasing' ? '↓ Decreasing Trend' : '→ Stable Trend'}
                                    </p>
                                </div>

                                <div className="border border-border bg-surface p-5">
                                    {/* Stability / Trust Score */}
                                    <p className="text-xs font-mono text-text-secondary mb-2">STABILITY SCORE</p>
                                    <p className="text-4xl font-bold text-text-primary">
                                        {data?.stability_score ?? "N/A"}
                                    </p>
                                    <div className="w-full bg-background h-1 mt-2">
                                        <div
                                            className={`h-1 ${!data?.stability_score ? 'bg-gray-700' : data.stability_score > 80 ? 'bg-green-500' : data.stability_score > 50 ? 'bg-yellow-500' : 'bg-red-500'}`}
                                            style={{ width: `${data?.stability_score ?? 0}%` }}
                                        />
                                    </div>
                                    <p className="text-xs text-text-secondary mt-1">
                                        {!data?.stability_score ? "Insufficient Data" : data.stability_score > 80 ? "High Reliability" : "Volatile Metrics"}
                                    </p>
                                </div>

                                <div className="border border-border bg-surface p-5">
                                    {/* CPI Card */}
                                    <p className="text-xs font-mono text-text-secondary mb-2">COMPETITIVE PRESSURE</p>
                                    <p className="text-4xl font-bold text-text-primary">
                                        {data?.cpi ? `${data.cpi.toFixed(2)}x` : "N/A"}
                                    </p>
                                    <p className={`text-xs mt-2 ${!data?.cpi ? 'text-text-secondary' : data.cpi > 1.0 ? 'text-green-500' : 'text-red-500'}`}>
                                        {data?.cpi && data.cpi > 1.0 ? "Market Leader 🏆" : "Challenger Position"}
                                    </p>
                                </div>

                                <div className="border border-border bg-surface p-5">
                                    <p className="text-xs font-mono text-text-secondary mb-2">#1 COMPETITOR</p>
                                    <p className="text-4xl font-bold text-text-primary truncate">
                                        {data?.competitor_ranking?.[0]?.name ?? "None"}
                                    </p>
                                    <p className="text-xs text-text-secondary mt-2">
                                        {data?.competitor_ranking?.[0]?.som ?? 0}% Share of Model
                                    </p>
                                </div>
                            </div>

                            {/* Attribution Funnel (Sankey) */}
                            <div className="mb-8">
                                <AIConversionFunnel />
                            </div>

                            {/* Charts Row */}
                            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                                <div className="border border-border bg-surface p-6">
                                    <h3 className="text-sm font-bold text-text-primary mb-4">Share of Model by AI</h3>
                                    <SoMChart data={data?.share_of_model ?? []} />
                                </div>

                                <div className="border border-border bg-surface p-6">
                                    <h3 className="text-sm font-bold text-text-primary mb-4">Competitor Ranking</h3>
                                    <CompetitorTable data={data?.competitor_ranking ?? []} />
                                </div>
                            </div>



                            {/* Perception & Persona Analysis */}
                            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                                <PersonaRadar data={[]} />
                                <SemanticPerceptualMap data={[]} />
                            </div>

                            {/* Market Discovery: Invisible Opponents */}
                            <div className="mb-8">
                                <InvisibleOpponents data={[]} />
                            </div>

                        </>
                    )}

                    {/* Insights Tab */}
                    {activeTab === "insights" && (
                        <div className="space-y-6">
                            <div className="border border-border bg-surface p-6">
                                <h3 className="text-lg font-bold text-text-primary mb-4">
                                    Why Competitors Are Winning
                                </h3>
                                <p className="text-sm text-text-secondary mb-6">
                                    Analysis based on 156 AI responses across GPT, Gemini, and Perplexity.
                                </p>

                                {/* Insight Cards */}
                                <div className="space-y-4">
                                    {data?.top_insights && data.top_insights.length > 0 ? (
                                        data.top_insights.map((insight, idx) => (
                                            <div key={idx} className="border border-border p-4 bg-background">
                                                <div className="flex items-start gap-4">
                                                    <div className="w-8 h-8 bg-primary/10 border border-primary/30 flex items-center justify-center text-primary text-sm">
                                                        {idx + 1}
                                                    </div>
                                                    <div className="flex-1">
                                                        <h4 className="font-bold text-text-primary capitalize">
                                                            {insight.type.replace("_", " ")}
                                                        </h4>
                                                        <p className="text-sm text-text-secondary mt-1">
                                                            {insight.description}
                                                        </p>
                                                        <div className="mt-3 p-3 bg-surface border border-border">
                                                            <p className="text-xs font-mono text-text-secondary">ACTION:</p>
                                                            <p className="text-sm text-text-primary">
                                                                {insight.action}
                                                            </p>
                                                        </div>
                                                    </div>
                                                </div>
                                            </div>
                                        ))
                                    ) : (
                                        <div className="text-center py-12 text-text-secondary">
                                            No specific insights generated for this scan yet.
                                        </div>
                                    )}
                                </div>
                            </div>

                            {/* RAG Fact-Check Feed */}
                            <div className="mt-8">
                                <FactCheckFeed
                                    items={[]}
                                    onPatch={(id) => console.log("Patching", id)}
                                />
                            </div>
                        </div>
                    )}

                    {/* Prompts Tab */}
                    {activeTab === "prompts" && (
                        <div className="border border-border bg-surface p-6">
                            <h3 className="text-lg font-bold text-text-primary mb-4">Prompt Coverage</h3>
                            <p className="text-sm text-text-secondary mb-6">
                                Prompts we tested and how you performed.
                            </p>

                            <div className="overflow-x-auto">
                                <table className="w-full text-sm">
                                    <thead>
                                        <tr className="border-b border-border text-left">
                                            <th className="pb-3 font-mono text-xs text-text-secondary">PROMPT</th>
                                            <th className="pb-3 font-mono text-xs text-text-secondary">GPT</th>
                                            <th className="pb-3 font-mono text-xs text-text-secondary">GEMINI</th>
                                            <th className="pb-3 font-mono text-xs text-text-secondary">PERPLEXITY</th>
                                            <th className="pb-3 font-mono text-xs text-text-secondary">STATUS</th>
                                            <th className="pb-3 font-mono text-xs text-text-secondary text-right">ACTION</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {data?.prompt_performance && data.prompt_performance.length > 0 ? (
                                            data.prompt_performance.map((perf, idx) => (
                                                <tr key={idx} className="border-b border-border hover:bg-surface/50 transition-colors group">
                                                    <td className="py-3 text-text-primary max-w-xs truncate font-medium">{perf.prompt}</td>
                                                    <td className={`py-3 ${perf.gpt === 1 ? 'text-green-500' : (typeof perf.gpt === 'number' ? 'text-yellow-500' : 'text-red-500')}`}>
                                                        {typeof perf.gpt === 'number' ? `✓ #${perf.gpt}` : '✗'}
                                                    </td>
                                                    <td className={`py-3 ${perf.gemini === 1 ? 'text-green-500' : (typeof perf.gemini === 'number' ? 'text-yellow-500' : 'text-red-500')}`}>
                                                        {typeof perf.gemini === 'number' ? `✓ #${perf.gemini}` : '✗'}
                                                    </td>
                                                    <td className={`py-3 ${perf.perplexity === 1 ? 'text-green-500' : (typeof perf.perplexity === 'number' ? 'text-yellow-500' : 'text-red-500')}`}>
                                                        {typeof perf.perplexity === 'number' ? `✓ #${perf.perplexity}` : '✗'}
                                                    </td>
                                                    <td className="py-3">
                                                        <span className={`px-2 py-1 text-xs font-bold rounded ${perf.status === 'WINNING' ? 'bg-green-500/10 text-green-500 border border-green-500/20' :
                                                            perf.status === 'PARTIAL' ? 'bg-yellow-500/10 text-yellow-500 border border-yellow-500/20' :
                                                                'bg-red-500/10 text-red-500 border border-red-500/20'
                                                            }`}>
                                                            {perf.status}
                                                        </span>
                                                    </td>
                                                    <td className="py-3 text-right">
                                                        <button
                                                            onClick={() => {
                                                                setSelectedPrompt({ prompt: perf.prompt, model: "perplexity" }); // Default to PPLX for demo
                                                                setHeatmapOpen(true);
                                                            }}
                                                            className="text-xs border border-border px-3 py-1.5 hover:bg-surface hover:text-text-primary transition-colors text-text-secondary opacity-0 group-hover:opacity-100"
                                                        >
                                                            Inspect Heatmap 🔍
                                                        </button>
                                                    </td>
                                                </tr>
                                            ))
                                        ) : (
                                            <tr>
                                                <td colSpan={6} className="py-8 text-center text-text-secondary">
                                                    No prompt performance data available.
                                                </td>
                                            </tr>
                                        )}
                                    </tbody>
                                </table>
                            </div>

                            <div className="mt-6 text-center">
                                <Link
                                    href="/prompts"
                                    className="text-sm text-text-secondary hover:text-text-primary transition-colors"
                                >
                                    View all 156 prompts →
                                </Link>
                            </div>
                        </div>
                    )}

                    {/* Actions Tab */}
                    {activeTab === "actions" && (
                        <div className="mb-8">
                            <ActionCenterBoard actions={[]} />
                        </div>
                    )}

                    {/* Content Tab */}
                    {activeTab === "content" && (
                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                            <CitabilityAudit assets={[]} />
                            <SocialTrustMonitor threads={[]} sentimentHistory={[]} />
                        </div>
                    )}
                </div>
            </div>

            <Footer />

            {/* V8 Heatmap Modal */}
            {selectedPrompt && (
                <CitationHeatmapModal
                    isOpen={heatmapOpen}
                    onClose={() => setHeatmapOpen(false)}
                    prompt={selectedPrompt.prompt}
                    model={selectedPrompt.model}
                />
            )}
        </div>
    );
}
