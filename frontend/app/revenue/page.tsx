"use client";

import { useState, useEffect } from "react";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { API_BASE_URL } from "@/lib/config";

interface AttributionReport {
    summary: {
        total_attributed_revenue: number;
        total_pipeline_generated: number;
        ai_referral_traffic: number;
        attribution_score: number;
    };
    hidden_journey: {
        detected_spikes: number;
        matches: Array<{
            scan_id: number;
            traffic_spike_time: string;
            estimated_visitors: number;
        }>;
    };
    referrals: {
        sources: Array<{
            source: string;
            medium: string;
            sessions: number;
        }>;
    };
    leads: {
        total_leads: number;
        details: Array<{
            company: string;
            source_field: string;
            deal_value: number;
            status: string;
        }>;
    };
    halo_effect: {
        correlation_score: number;
        som_trend: string;
        branded_search_trend: string;
    };
}

export default function RevenuePage() {
    const [report, setReport] = useState<AttributionReport | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetch(`${API_BASE_URL}/attribution/report`)
            .then(res => res.json())
            .then(data => {
                setReport(data);
                setLoading(false);
            })
            .catch(err => {
                console.error("Failed to load report", err);
                setLoading(false);
            });
    }, []);

    if (loading) {
        return (
            <div className="min-h-screen bg-background flex items-center justify-center">
                <div className="animate-pulse font-mono text-text-secondary">CALCULATING REVENUE ATTRIBUTION...</div>
            </div>
        );
    }

    if (!report) return null;

    return (
        <div className="min-h-screen bg-background text-foreground">
            <Navbar />

            <div className="pt-24 pb-12 px-6">
                <div className="max-w-7xl mx-auto">
                    {/* Header */}
                    <div className="mb-12">
                        <h1 className="text-3xl font-bold text-text-primary tracking-tight">Revenue Attribution</h1>
                        <p className="text-text-secondary mt-2 max-w-2xl">
                            Connecting AI Visibility (SoM) to downstream revenue, traffic, and pipeline.
                        </p>
                    </div>

                    {/* Executive Summary Cards */}
                    <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-12">
                        <div className="bg-surface border border-border p-6">
                            <p className="text-xs font-mono text-text-secondary uppercase mb-2">Attributed Revenue</p>
                            <p className="text-3xl font-bold text-green-500">
                                ${(report.summary.total_attributed_revenue / 1000).toFixed(1)}k
                            </p>
                            <p className="text-xs text-text-secondary mt-1">Closed Won Deals</p>
                        </div>
                        <div className="bg-surface border border-border p-6">
                            <p className="text-xs font-mono text-text-secondary uppercase mb-2">Pipeline Generated</p>
                            <p className="text-3xl font-bold text-text-primary">
                                ${(report.summary.total_pipeline_generated / 1000).toFixed(1)}k
                            </p>
                            <p className="text-xs text-text-secondary mt-1">All Opportunities</p>
                        </div>
                        <div className="bg-surface border border-border p-6">
                            <p className="text-xs font-mono text-text-secondary uppercase mb-2">AI Traffic</p>
                            <p className="text-3xl font-bold text-text-primary">
                                {report.summary.ai_referral_traffic}
                            </p>
                            <p className="text-xs text-text-secondary mt-1">Direct Referrals + Spikes</p>
                        </div>
                        <div className="bg-surface border border-border p-6 relative overflow-hidden">
                            <div className="absolute top-0 right-0 w-16 h-16 bg-gradient-to-br from-text-primary/10 to-transparent rounded-bl-full" />
                            <p className="text-xs font-mono text-text-secondary uppercase mb-2">Attribution Score</p>
                            <p className="text-3xl font-bold text-text-primary">
                                {report.summary.attribution_score}/100
                            </p>
                            <p className="text-xs text-text-secondary mt-1">Confidence Level</p>
                        </div>
                    </div>

                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                        {/* 1. Hidden Journey (Direct Traffic) */}
                        <div className="bg-surface border border-border p-8">
                            <h2 className="text-lg font-bold text-text-primary mb-4 flex items-center gap-2">
                                <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
                                Hidden Journey Detection
                            </h2>
                            <p className="text-sm text-text-secondary mb-6">
                                Correlating "Direct Traffic" spikes with high-visibility AI recommendations within a 1-hour window.
                            </p>

                            <div className="space-y-4">
                                {report.hidden_journey.matches.length > 0 ? (
                                    report.hidden_journey.matches.map((match, i) => (
                                        <div key={i} className="flex items-center justify-between border-b border-border pb-4 last:border-0">
                                            <div>
                                                <p className="text-sm font-bold text-text-primary">Traffic Spike Detected</p>
                                                <p className="text-xs text-text-secondary font-mono mt-1">
                                                    {new Date(match.traffic_spike_time).toLocaleString()}
                                                </p>
                                            </div>
                                            <div className="text-right">
                                                <p className="text-sm font-bold text-text-primary">+{match.estimated_visitors} Visitors</p>
                                                <p className="text-[10px] text-text-secondary uppercase">Est. from AI</p>
                                            </div>
                                        </div>
                                    ))
                                ) : (
                                    <p className="text-sm text-text-secondary italic">No correlation spikes detected recently.</p>
                                )}
                            </div>
                        </div>

                        {/* 3. Lead Attribution */}
                        <div className="bg-surface border border-border p-8">
                            <h2 className="text-lg font-bold text-text-primary mb-4 flex items-center gap-2">
                                <span className="w-2 h-2 bg-purple-500 rounded-full"></span>
                                Pipeline Attribution
                            </h2>
                            <p className="text-sm text-text-secondary mb-6">
                                Leads explicitly citing "ChatGPT", "Perplexity", or "AI" as their source in CRM.
                            </p>

                            <div className="overflow-x-auto">
                                <table className="w-full text-sm text-left">
                                    <thead className="text-xs text-text-secondary font-mono uppercase bg-background/50">
                                        <tr>
                                            <th className="px-4 py-3">Company</th>
                                            <th className="px-4 py-3">Source</th>
                                            <th className="px-4 py-3">Value</th>
                                            <th className="px-4 py-3">Status</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-border">
                                        {report.leads.details.map((lead, i) => (
                                            <tr key={i} className="hover:bg-background/50 transition-colors">
                                                <td className="px-4 py-3 font-medium text-text-primary">{lead.company}</td>
                                                <td className="px-4 py-3 text-text-secondary">{lead.source_field}</td>
                                                <td className="px-4 py-3 text-text-primary font-mono">${lead.deal_value.toLocaleString()}</td>
                                                <td className="px-4 py-3">
                                                    <span className={`text-[10px] px-2 py-1 rounded-full border ${lead.status === 'Closed Won' ? 'border-green-500/30 text-green-500 bg-green-500/10' :
                                                            lead.status === 'Qualified' ? 'border-yellow-500/30 text-yellow-500 bg-yellow-500/10' :
                                                                'border-border text-text-secondary'
                                                        }`}>
                                                        {lead.status.toUpperCase()}
                                                    </span>
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>

                        {/* 2. Referral Traffic */}
                        <div className="bg-surface border border-border p-8">
                            <h2 className="text-lg font-bold text-text-primary mb-4 flex items-center gap-2">
                                <span className="w-2 h-2 bg-orange-500 rounded-full"></span>
                                Citation Referrals
                            </h2>
                            <p className="text-sm text-text-secondary mb-6">
                                Direct clicks from AI citations (e.g., Perplexity, Gemini) captured via UTMs.
                            </p>
                            <div className="space-y-3">
                                {report.referrals.sources.map((ref, i) => (
                                    <div key={i} className="flex items-center justify-between p-3 bg-background border border-border">
                                        <div className="flex items-center gap-3">
                                            <div className="w-8 h-8 flex items-center justify-center bg-surface border border-border text-xs font-bold text-text-secondary uppercase">
                                                {ref.source.substring(0, 2)}
                                            </div>
                                            <div>
                                                <p className="text-sm font-bold text-text-primary capitalize">{ref.source}</p>
                                                <p className="text-xs text-text-secondary">{ref.medium}</p>
                                            </div>
                                        </div>
                                        <div className="text-right">
                                            <p className="text-lg font-bold text-text-primary">{ref.sessions}</p>
                                            <p className="text-[10px] text-text-secondary uppercase">Sessions</p>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* 4. Halo Effect */}
                        <div className="bg-surface border border-border p-8">
                            <h2 className="text-lg font-bold text-text-primary mb-4 flex items-center gap-2">
                                <span className="w-2 h-2 bg-text-primary rounded-full"></span>
                                The Halo Effect
                            </h2>
                            <p className="text-sm text-text-secondary mb-6">
                                Correlation between Search Volume and Share of Model (SoM).
                            </p>

                            <div className="grid grid-cols-2 gap-6">
                                <div className="p-4 bg-background border border-border text-center">
                                    <p className="text-xs text-text-secondary mb-2 uppercase">SoM Trend (30d)</p>
                                    <p className="text-2xl font-bold text-text-primary">{report.halo_effect.som_trend}</p>
                                </div>
                                <div className="p-4 bg-background border border-border text-center">
                                    <p className="text-xs text-text-secondary mb-2 uppercase">Search Volume (30d)</p>
                                    <p className="text-2xl font-bold text-text-primary">{report.halo_effect.branded_search_trend}</p>
                                </div>
                            </div>

                            <div className="mt-6 p-4 border border-green-500/20 bg-green-500/5">
                                <div className="flex justify-between items-center mb-2">
                                    <p className="text-sm font-bold text-green-500">Strong Correlation Detected</p>
                                    <p className="text-xs font-mono text-green-500">R = {report.halo_effect.correlation_score}</p>
                                </div>
                                <p className="text-xs text-text-secondary leading-relaxed">
                                    When your Share of Model increases, we see a corresponding lift in branded search volume within ~48 hours.
                                </p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <Footer />
        </div>
    );
}
