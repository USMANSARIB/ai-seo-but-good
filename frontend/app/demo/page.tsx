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

export default function DemoPage() {
    const [data, setData] = useState<DashboardData | null>(null);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState<"overview" | "insights" | "prompts">("overview");

    useEffect(() => {
        // Fetch from DEMO endpoint
        fetch("http://127.0.0.1:8000/dashboard/demo-stats")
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
            
            {/* Demo Banner */}
            <div className="bg-yellow-500/10 border-b border-yellow-500/20 py-2 text-center text-xs text-yellow-500 font-mono fixed top-16 w-full z-40 backdrop-blur-sm">
                ⚠ DEMO MODE: Viewing sample data for "HubSpot"
            </div>

            <div className="pt-32 pb-12 px-6">
                <div className="max-w-7xl mx-auto">
                    {/* Header */}
                    <div className="flex flex-col md:flex-row md:items-center justify-between mb-8">
                        <div>
                            <h1 className="text-2xl font-bold text-text-primary">ModelScope AI / Dashboard</h1>
                            <p className="text-sm text-text-secondary mt-1">Share of Model Intelligence (Demo)</p>
                        </div>
                        <div className="flex items-center gap-4 mt-4 md:mt-0">
                            <Link
                                href="/onboarding"
                                className="bg-text-primary text-background px-4 py-2 text-sm font-bold hover:bg-white transition-colors"
                            >
                                Start Real Scan →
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
                    
                    {/* (Other tabs omitted for brevity in Demo but could be included) */}
                    {activeTab === "insights" && <div className="text-text-secondary p-8 text-center border border-border">Insights available in full demo</div>}
                    {activeTab === "prompts" && <div className="text-text-secondary p-8 text-center border border-border">Prompt coverage available in full demo</div>}
                </div>
            </div>

            <Footer />
        </div>
    );
}
