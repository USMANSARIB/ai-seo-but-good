"use client";

import { useState, useEffect } from "react";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import { API_BASE_URL } from "@/lib/config";

interface ActionItem {
    id: string;
    title: string;
    description: string;
    category: string;
    priority: string;
    impact: number;
    effort: string;
    link?: string;
}

export default function ActionCenterPage() {
    const [actions, setActions] = useState<ActionItem[]>([]);
    const [loading, setLoading] = useState(true);
    const [llmsTxt, setLlmsTxt] = useState<string | null>(null);
    const [showLlmsModal, setShowLlmsModal] = useState(false);

    useEffect(() => {
        // Fetch Actions
        fetch(`${API_BASE_URL}/dashboard/actions`)
            .then(res => res.json())
            .then(data => {
                setActions(data.actions || []);
                setLoading(false);
            })
            .catch(err => {
                console.error("Failed to load actions:", err);
                setLoading(false);
            });
    }, []);

    const fetchLlmsTxt = () => {
        fetch(`${API_BASE_URL}/tools/llmstxt`)
            .then(res => res.json())
            .then(data => {
                setLlmsTxt(data.content);
                setShowLlmsModal(true);
            });
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-background flex items-center justify-center">
                <div className="animate-pulse font-mono text-text-secondary">CALCULATING REMEDIATION STEPS...</div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-background text-foreground">
            <Navbar />

            <div className="pt-24 pb-12 px-6">
                <div className="max-w-6xl mx-auto">
                    {/* Header */}
                    <div className="mb-12">
                        <h1 className="text-3xl font-bold text-text-primary tracking-tight">Action Center</h1>
                        <p className="text-text-secondary mt-2 max-w-2xl">
                            Prioritized remediation steps to close competitive narrative gaps and optimize for 2026 AI citation patterns.
                        </p>
                    </div>

                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                        {/* Main Action List */}
                        <div className="lg:col-span-2 space-y-4">
                            <h2 className="text-sm font-mono text-text-secondary uppercase tracking-widest mb-4">Fix-It Checklist</h2>

                            {actions.length > 0 ? (
                                actions.map((action) => (
                                    <div key={action.id} className="group border border-border bg-surface hover:border-text-primary transition-all p-6">
                                        <div className="flex items-start justify-between">
                                            <div className="flex-1">
                                                <div className="flex items-center gap-3 mb-2">
                                                    <span className={`text-[10px] font-mono px-2 py-0.5 border ${action.priority === 'critical' ? 'border-red-500/50 text-red-500 bg-red-500/5' :
                                                        action.priority === 'high' ? 'border-yellow-500/50 text-yellow-500 bg-yellow-500/5' :
                                                            'border-border text-text-secondary'
                                                        }`}>
                                                        {action.priority.toUpperCase()}
                                                    </span>
                                                    <span className="text-[10px] font-mono text-text-secondary uppercase">{action.category}</span>
                                                </div>
                                                <h3 className="text-lg font-bold text-text-primary mb-2">{action.title}</h3>
                                                <p className="text-sm text-text-secondary leading-relaxed mb-4">
                                                    {action.description}
                                                </p>

                                                <div className="flex items-center gap-6">
                                                    <div>
                                                        <p className="text-[10px] font-mono text-text-secondary mb-1 uppercase">Visibility Impact</p>
                                                        <div className="w-32 h-1 bg-background border border-border">
                                                            <div className="h-full bg-text-primary" style={{ width: `${action.impact}%` }} />
                                                        </div>
                                                    </div>
                                                    <div>
                                                        <p className="text-[10px] font-mono text-text-secondary mb-1 uppercase">Effort</p>
                                                        <p className="text-xs text-text-primary font-bold uppercase">{action.effort}</p>
                                                    </div>
                                                </div>
                                            </div>

                                            <button
                                                onClick={() => action.link?.startsWith('/api') ? fetchLlmsTxt() : null}
                                                className="opacity-0 group-hover:opacity-100 transition-opacity bg-text-primary text-background px-4 py-2 text-xs font-bold"
                                            >
                                                EXECUTE →
                                            </button>
                                        </div>
                                    </div>
                                ))
                            ) : (
                                <div className="border border-border border-dashed p-12 text-center">
                                    <p className="text-text-secondary italic">No actions pending. Run a scan to generate insights.</p>
                                </div>
                            )}
                        </div>

                        {/* Sidebar Tools */}
                        <div className="space-y-6">
                            <div className="border border-border bg-surface p-6">
                                <h2 className="text-sm font-mono text-text-secondary uppercase tracking-widest mb-4">Strategic Assets</h2>
                                <div className="space-y-4">
                                    <button
                                        onClick={fetchLlmsTxt}
                                        className="w-full text-left p-4 border border-border bg-background hover:border-text-primary transition-colors group"
                                    >
                                        <div className="text-xs font-mono text-text-secondary mb-1">STANDARD: 2026.01</div>
                                        <div className="text-sm font-bold text-text-primary">Generate llms.txt</div>
                                        <div className="text-xs text-text-secondary mt-1 group-hover:text-text-primary transition-colors">Configure machine-readable guide →</div>
                                    </button>

                                    <div className="p-4 border border-border bg-background/50">
                                        <div className="text-xs font-mono text-text-secondary mb-1">COMING SOON</div>
                                        <div className="text-sm font-bold text-text-secondary">Knowledge Patching</div>
                                        <div className="text-xs text-text-secondary/50 mt-1 italic">Wikipedia/Wikidata authority manager</div>
                                    </div>
                                </div>
                            </div>

                            <div className="border border-border bg-surface p-6">
                                <h2 className="text-sm font-mono text-text-secondary uppercase tracking-widest mb-4">Executive Summary</h2>
                                <div className="space-y-4">
                                    <div className="flex justify-between items-end border-b border-border pb-2">
                                        <span className="text-xs text-text-secondary font-mono">Total Tasks</span>
                                        <span className="text-lg font-bold text-text-primary">{actions.length}</span>
                                    </div>
                                    <div className="flex justify-between items-end border-b border-border pb-2">
                                        <span className="text-xs text-text-secondary font-mono">Critical Items</span>
                                        <span className="text-lg font-bold text-red-500">{actions.filter(a => a.priority === 'critical').length}</span>
                                    </div>
                                    <div className="flex justify-between items-end border-b border-border pb-2">
                                        <span className="text-xs text-text-secondary font-mono">Estimated Lift</span>
                                        <span className="text-lg font-bold text-green-500">+12.4%</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            {/* llms.txt Modal */}
            {showLlmsModal && (
                <div className="fixed inset-0 bg-background/90 backdrop-blur-sm z-50 flex items-center justify-center p-6">
                    <div className="bg-surface border border-border w-full max-w-2xl max-h-[80vh] flex flex-col">
                        <div className="p-6 border-b border-border flex justify-between items-center">
                            <div>
                                <h3 className="text-lg font-bold text-text-primary">llms.txt Generator</h3>
                                <p className="text-xs text-text-secondary mt-1">Deploy this at your root directory (yourbrand.com/llms.txt)</p>
                            </div>
                            <button
                                onClick={() => setShowLlmsModal(false)}
                                className="text-text-secondary hover:text-text-primary"
                            >
                                [CLOSE]
                            </button>
                        </div>
                        <div className="flex-1 overflow-auto p-6 bg-black">
                            <pre className="text-sm font-mono text-green-500 leading-relaxed">
                                {llmsTxt}
                            </pre>
                        </div>
                        <div className="p-6 border-t border-border flex justify-end gap-4">
                            <button
                                onClick={() => {
                                    navigator.clipboard.writeText(llmsTxt || "");
                                    alert("Copied to clipboard");
                                }}
                                className="px-6 py-2 border border-border text-text-primary text-sm font-bold hover:bg-white/5"
                            >
                                COPY CONTENT
                            </button>
                            <button className="px-6 py-2 bg-text-primary text-background text-sm font-bold hover:bg-white">
                                DOWNLOAD .TXT
                            </button>
                        </div>
                    </div>
                </div>
            )}

            <Footer />
        </div>
    );
}
