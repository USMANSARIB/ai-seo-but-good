"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import SoMChart from "@/components/dashboard/SoMChart";
import CompetitorTable from "@/components/dashboard/CompetitorTable";

interface DashboardData {
    share_of_model: { model: string; value: number }[];
    competitor_ranking: { name: string; som: number; trend: number }[];
    your_som?: number;
    your_brand?: string;
    top_insights?: { type: string; description: string; action: string }[];
}

export default function DashboardPage() {
    const [data, setData] = useState<DashboardData | null>(null);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState<"overview" | "insights" | "prompts">("overview");

    useEffect(() => {
        fetch("http://127.0.0.1:8000/dashboard/stats")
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

    return (
        <div className="min-h-screen bg-background text-foreground">
            <Navbar />

            <div className="pt-24 pb-12 px-6">
                <div className="max-w-7xl mx-auto">
                    {/* Header */}
                    <div className="flex flex-col md:flex-row md:items-center justify-between mb-8">
                        <div>
                            <h1 className="text-2xl font-bold text-text-primary">ModelScope AI / Dashboard</h1>
                            <p className="text-sm text-text-secondary mt-1">Share of Model Intelligence</p>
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
                    <div className="flex border-b border-border mb-8">
                        <button
                            onClick={() => setActiveTab("overview")}
                            className={`px-6 py-3 text-sm font-bold transition-colors ${activeTab === "overview"
                                ? "text-text-primary border-b-2 border-text-primary"
                                : "text-text-secondary hover:text-text-primary"
                                }`}
                        >
                            Overview
                        </button>
                        <button
                            onClick={() => setActiveTab("insights")}
                            className={`px-6 py-3 text-sm font-bold transition-colors ${activeTab === "insights"
                                ? "text-text-primary border-b-2 border-text-primary"
                                : "text-text-secondary hover:text-text-primary"
                                }`}
                        >
                            Why We Lose
                        </button>
                        <button
                            onClick={() => setActiveTab("prompts")}
                            className={`px-6 py-3 text-sm font-bold transition-colors ${activeTab === "prompts"
                                ? "text-text-primary border-b-2 border-text-primary"
                                : "text-text-secondary hover:text-text-primary"
                                }`}
                        >
                            Prompt Coverage
                        </button>
                    </div>

                    {/* Overview Tab */}
                    {activeTab === "overview" && (
                        <>
                            {/* KPI Cards */}
                            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
                                <div className="border border-border bg-surface p-5">
                                    <p className="text-xs font-mono text-text-secondary mb-2">YOUR SOM</p>
                                    <p className="text-4xl font-bold text-text-primary">
                                        {data?.your_som ?? 42}%
                                    </p>
                                    <p className="text-xs text-green-500 mt-2">↑ 3.2% from last scan</p>
                                </div>

                                <div className="border border-border bg-surface p-5">
                                    <p className="text-xs font-mono text-text-secondary mb-2">TOP MODEL</p>
                                    <p className="text-4xl font-bold text-text-primary">GPT-4</p>
                                    <p className="text-xs text-text-secondary mt-2">Best visibility source</p>
                                </div>

                                <div className="border border-border bg-surface p-5">
                                    <p className="text-xs font-mono text-text-secondary mb-2">#1 COMPETITOR</p>
                                    <p className="text-4xl font-bold text-text-primary">
                                        {data?.competitor_ranking?.[0]?.name ?? "Salesforce"}
                                    </p>
                                    <p className="text-xs text-red-500 mt-2">
                                        {data?.competitor_ranking?.[0]?.som ?? 58}% SoM
                                    </p>
                                </div>

                                <div className="border border-border bg-surface p-5">
                                    <p className="text-xs font-mono text-text-secondary mb-2">PROMPTS ANALYZED</p>
                                    <p className="text-4xl font-bold text-text-primary">156</p>
                                    <p className="text-xs text-text-secondary mt-2">Last scan: 2 hours ago</p>
                                </div>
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
                                    <div className="border border-border p-4 bg-background">
                                        <div className="flex items-start gap-4">
                                            <div className="w-8 h-8 bg-red-500/10 border border-red-500/30 flex items-center justify-center text-red-500 text-sm">
                                                1
                                            </div>
                                            <div className="flex-1">
                                                <h4 className="font-bold text-text-primary">Citation Gap</h4>
                                                <p className="text-sm text-text-secondary mt-1">
                                                    Salesforce has 12 more AI-cited sources than you. AI frequently cites their pricing page and comparison articles.
                                                </p>
                                                <div className="mt-3 p-3 bg-surface border border-border">
                                                    <p className="text-xs font-mono text-text-secondary">ACTION:</p>
                                                    <p className="text-sm text-text-primary">
                                                        Create a detailed pricing page and "vs Competitor" comparison content.
                                                    </p>
                                                </div>
                                            </div>
                                        </div>
                                    </div>

                                    <div className="border border-border p-4 bg-background">
                                        <div className="flex items-start gap-4">
                                            <div className="w-8 h-8 bg-orange-500/10 border border-orange-500/30 flex items-center justify-center text-orange-500 text-sm">
                                                2
                                            </div>
                                            <div className="flex-1">
                                                <h4 className="font-bold text-text-primary">Feature Narrative Gap</h4>
                                                <p className="text-sm text-text-secondary mt-1">
                                                    Zoho is associated with 'ease of use' 8 times, you only 2 times. AI sees them as simpler.
                                                </p>
                                                <div className="mt-3 p-3 bg-surface border border-border">
                                                    <p className="text-xs font-mono text-text-secondary">ACTION:</p>
                                                    <p className="text-sm text-text-primary">
                                                        Strengthen your 'ease of use' narrative in public content and documentation.
                                                    </p>
                                                </div>
                                            </div>
                                        </div>
                                    </div>

                                    <div className="border border-border p-4 bg-background">
                                        <div className="flex items-start gap-4">
                                            <div className="w-8 h-8 bg-yellow-500/10 border border-yellow-500/30 flex items-center justify-center text-yellow-500 text-sm">
                                                3
                                            </div>
                                            <div className="flex-1">
                                                <h4 className="font-bold text-text-primary">Position Gap</h4>
                                                <p className="text-sm text-text-secondary mt-1">
                                                    You are recommended but never as the first choice. AI considers you a secondary option.
                                                </p>
                                                <div className="mt-3 p-3 bg-surface border border-border">
                                                    <p className="text-xs font-mono text-text-secondary">ACTION:</p>
                                                    <p className="text-sm text-text-primary">
                                                        Identify what makes #1 choices stand out and address those gaps.
                                                    </p>
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                </div>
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
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr className="border-b border-border">
                                            <td className="py-3 text-text-primary">Best CRM for small teams</td>
                                            <td className="py-3 text-green-500">✓ #1</td>
                                            <td className="py-3 text-yellow-500">✓ #2</td>
                                            <td className="py-3 text-green-500">✓ #1</td>
                                            <td className="py-3"><span className="px-2 py-1 bg-green-500/10 text-green-500 text-xs">WINNING</span></td>
                                        </tr>
                                        <tr className="border-b border-border">
                                            <td className="py-3 text-text-primary">HubSpot alternatives</td>
                                            <td className="py-3 text-yellow-500">✓ #3</td>
                                            <td className="py-3 text-red-500">✗</td>
                                            <td className="py-3 text-yellow-500">✓ #2</td>
                                            <td className="py-3"><span className="px-2 py-1 bg-yellow-500/10 text-yellow-500 text-xs">PARTIAL</span></td>
                                        </tr>
                                        <tr className="border-b border-border">
                                            <td className="py-3 text-text-primary">Best CRM in India</td>
                                            <td className="py-3 text-red-500">✗</td>
                                            <td className="py-3 text-red-500">✗</td>
                                            <td className="py-3 text-red-500">✗</td>
                                            <td className="py-3"><span className="px-2 py-1 bg-red-500/10 text-red-500 text-xs">LOSING</span></td>
                                        </tr>
                                        <tr className="border-b border-border">
                                            <td className="py-3 text-text-primary">CRM for remote teams</td>
                                            <td className="py-3 text-green-500">✓ #1</td>
                                            <td className="py-3 text-green-500">✓ #1</td>
                                            <td className="py-3 text-green-500">✓ #1</td>
                                            <td className="py-3"><span className="px-2 py-1 bg-green-500/10 text-green-500 text-xs">WINNING</span></td>
                                        </tr>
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
                </div>
            </div>

            <Footer />
        </div>
    );
}
