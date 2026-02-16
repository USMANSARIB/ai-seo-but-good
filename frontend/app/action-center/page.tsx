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
    const [showLlmsModal, setShowLlmsModal] = useState(false);
    const [llmsTxt, setLlmsTxt] = useState<string | null>(null);

    const [showWikiModal, setShowWikiModal] = useState(false);
    const [wikiQuery, setWikiQuery] = useState("");
    const [wikiResults, setWikiResults] = useState<any[]>([]);
    const [selectedEntity, setSelectedEntity] = useState<any>(null);
    const [wikiDraft, setWikiDraft] = useState<any>(null);
    const [wikiStep, setWikiStep] = useState<"SEARCH" | "EDIT" | "REVIEW">("SEARCH");
    const [newValue, setNewValue] = useState("");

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

    const handleGenerateLlmsTxt = () => {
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
                                                onClick={() => action.link?.startsWith('/api') ? console.log('Execute:', action.link) : null}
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
                            <div className="bg-surface border border-border p-6">
                                <h3 className="text-sm font-bold text-text-primary mb-4 uppercase tracking-widest flex items-center gap-2">
                                    <span className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></span>
                                    Strategic Assets
                                </h3>
                                <div className="space-y-3">
                                    <button
                                        onClick={handleGenerateLlmsTxt}
                                        className="w-full text-left p-4 border border-border bg-background hover:bg-white/5 transition-colors group"
                                    >
                                        <div className="flex justify-between items-center mb-1">
                                            <span className="text-sm font-bold text-text-primary group-hover:text-blue-400 transition-colors">Generate llms.txt</span>
                                            <span className="text-[10px] bg-blue-500/10 text-blue-500 px-2 py-0.5 rounded border border-blue-500/20">RECOMMENDED</span>
                                        </div>
                                        <p className="text-xs text-text-secondary">Create a machine-readable index for AI crawlers.</p>
                                    </button>

                                    <button
                                        onClick={() => setShowWikiModal(true)}
                                        className="w-full text-left p-4 border border-border bg-background hover:bg-white/5 transition-colors group"
                                    >
                                        <div className="flex justify-between items-center mb-1">
                                            <span className="text-sm font-bold text-text-primary group-hover:text-pink-400 transition-colors">Wikidata Patcher</span>
                                            <span className="text-[10px] bg-pink-500/10 text-pink-500 px-2 py-0.5 rounded border border-pink-500/20">REMEDIAL</span>
                                        </div>
                                        <p className="text-xs text-text-secondary">Correct hallucinations by updating the Knowledge Graph source.</p>
                                    </button>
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

            {/* Wikidata Patcher Modal */}
            {showWikiModal && (
                <div className="fixed inset-0 bg-background/90 backdrop-blur-sm z-50 flex items-center justify-center p-6">
                    <div className="bg-surface border border-border w-full max-w-2xl flex flex-col shadow-2xl max-h-[90vh] overflow-y-auto">
                        <div className="p-6 border-b border-border flex justify-between items-center bg-background/50 sticky top-0 z-10 backdrop-blur-md">
                            <div>
                                <h3 className="text-lg font-bold text-text-primary flex items-center gap-2">
                                    <span className="w-2 h-2 bg-pink-500 rounded-sm"></span>
                                    Wikidata Knowledge Patcher
                                </h3>
                                <p className="text-xs text-text-secondary mt-1">Correct AI hallucinations at the source.</p>
                            </div>
                            <button onClick={() => setShowWikiModal(false)} className="text-text-secondary hover:text-text-primary">[CLOSE]</button>
                        </div>

                        <div className="p-6 min-h-[400px]">
                            {wikiStep === "SEARCH" && (
                                <div className="space-y-6">
                                    <div className="flex gap-4">
                                        <input
                                            type="text"
                                            value={wikiQuery}
                                            onChange={(e) => setWikiQuery(e.target.value)}
                                            placeholder="Enter brand name (e.g. 'ModelScope')"
                                            className="flex-1 bg-background border border-border p-3 text-sm text-text-primary placeholder:text-text-secondary/50 focus:border-pink-500 outline-none transition-colors"
                                        />
                                        <button
                                            onClick={() => {
                                                if (!wikiQuery) return;
                                                fetch(`${API_BASE_URL}/patch/wikidata/search?query=${encodeURIComponent(wikiQuery)}`)
                                                    .then(res => res.json())
                                                    .then(data => setWikiResults(data.results));
                                            }}
                                            className="px-6 py-2 bg-pink-500/10 border border-pink-500/50 text-pink-500 hover:bg-pink-500 hover:text-white transition-colors text-sm font-bold uppercase"
                                        >
                                            Search
                                        </button>
                                    </div>

                                    <div className="space-y-2">
                                        {wikiResults.map(entity => (
                                            <button
                                                key={entity.id}
                                                onClick={() => {
                                                    setSelectedEntity(entity);
                                                    setWikiStep("EDIT");
                                                }}
                                                className="w-full text-left p-4 border border-border hover:bg-white/5 transition-colors flex justify-between items-start group"
                                            >
                                                <div>
                                                    <div className="flex items-center gap-2 mb-1">
                                                        <span className="font-bold text-text-primary group-hover:text-pink-400">{entity.label}</span>
                                                        <span className="text-[10px] bg-white/10 px-1.5 rounded text-text-secondary">{entity.id}</span>
                                                    </div>
                                                    <p className="text-xs text-text-secondary line-clamp-1">{entity.description}</p>
                                                </div>
                                                <span className="text-xs text-pink-500 opacity-0 group-hover:opacity-100 transition-opacity uppercase font-bold tracking-wider">Select &rarr;</span>
                                            </button>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {wikiStep === "EDIT" && selectedEntity && (
                                <div className="space-y-6">
                                    <div className="bg-background p-4 border border-border mb-6">
                                        <p className="text-xs text-text-secondary uppercase mb-1">Editing Entity</p>
                                        <h4 className="text-lg font-bold text-text-primary">{selectedEntity.label} <span className="text-sm font-normal text-text-secondary">({selectedEntity.id})</span></h4>
                                        <a href={selectedEntity.url} target="_blank" className="text-xs text-pink-500 hover:underline">View on Wikidata &nearr;</a>
                                    </div>

                                    <div className="space-y-4">
                                        <div>
                                            <label className="block text-xs font-bold text-text-secondary mb-2 uppercase">Property to Update</label>
                                            <select className="w-full bg-background border border-border p-3 text-sm text-text-primary outline-none">
                                                <option value="P856">Official Website (P856)</option>
                                                <option value="P159">Headquarters (P159)</option>
                                                <option value="P112">Founded By (P112)</option>
                                            </select>
                                        </div>
                                        <div>
                                            <label className="block text-xs font-bold text-text-secondary mb-2 uppercase">New Value</label>
                                            <input
                                                type="text"
                                                value={newValue}
                                                onChange={(e) => setNewValue(e.target.value)}
                                                placeholder="https://..."
                                                className="w-full bg-background border border-border p-3 text-sm text-text-primary focus:border-pink-500 outline-none"
                                            />
                                        </div>
                                    </div>

                                    <div className="flex justify-end gap-3 mt-8">
                                        <button onClick={() => setWikiStep("SEARCH")} className="px-4 py-2 text-text-secondary hover:text-text-primary text-sm">Back</button>
                                        <button
                                            onClick={() => {
                                                fetch(`${API_BASE_URL}/patch/wikidata/draft`, {
                                                    method: "POST",
                                                    headers: { "Content-Type": "application/json" },
                                                    body: JSON.stringify({
                                                        entity_id: selectedEntity.id,
                                                        property_id: "P856",
                                                        new_value: newValue
                                                    })
                                                })
                                                    .then(res => res.json())
                                                    .then(data => {
                                                        setWikiDraft(data.draft);
                                                        setWikiStep("REVIEW");
                                                    });
                                            }}
                                            className="px-6 py-2 bg-pink-500 text-white text-sm font-bold hover:bg-pink-400"
                                        >
                                            DRAFT UPDATE
                                        </button>
                                    </div>
                                </div>
                            )}

                            {wikiStep === "REVIEW" && wikiDraft && (
                                <div className="space-y-6">
                                    <div className="bg-green-500/10 border border-green-500/20 p-4 text-center">
                                        <p className="text-green-500 font-bold text-sm">PATCH READY FOR REVIEW</p>
                                    </div>

                                    <div className="font-mono text-xs bg-black p-4 border border-border space-y-2">
                                        <div className="flex gap-4">
                                            <span className="text-text-secondary w-20">ACTION:</span>
                                            <span className="text-pink-500 font-bold">{wikiDraft.action.toUpperCase()}</span>
                                        </div>
                                        <div className="flex gap-4">
                                            <span className="text-text-secondary w-20">ENTITY:</span>
                                            <span className="text-text-primary">{wikiDraft.entity_label} ({wikiDraft.entity_id})</span>
                                        </div>
                                        <div className="flex gap-4">
                                            <span className="text-text-secondary w-20">PROPERTY:</span>
                                            <span className="text-text-primary">{wikiDraft.property}</span>
                                        </div>
                                        <div className="flex gap-4">
                                            <span className="text-text-secondary w-20">OLD:</span>
                                            <span className="text-red-400 line-through">
                                                {wikiDraft.old_values.length > 0 ? wikiDraft.old_values[0] : "(empty)"}
                                            </span>
                                        </div>
                                        <div className="flex gap-4">
                                            <span className="text-text-secondary w-20">NEW:</span>
                                            <span className="text-green-400 font-bold">{wikiDraft.new_value}</span>
                                        </div>
                                    </div>

                                    <div className="flex justify-end gap-3 pt-6 border-t border-border">
                                        <button onClick={() => setWikiStep("EDIT")} className="px-4 py-2 text-text-secondary hover:text-text-primary text-sm">Edit</button>
                                        <button
                                            onClick={() => {
                                                fetch(`${API_BASE_URL}/patch/wikidata/apply`, {
                                                    method: "POST",
                                                    headers: { "Content-Type": "application/json" },
                                                    body: JSON.stringify({ draft: wikiDraft })
                                                })
                                                    .then(res => res.json())
                                                    .then(() => {
                                                        alert("Patch submitted successfully!");
                                                        setShowWikiModal(false);
                                                        setWikiStep("SEARCH");
                                                        setWikiQuery("");
                                                        setWikiResults([]);
                                                    });
                                            }}
                                            className="px-6 py-2 bg-pink-500 text-white text-sm font-bold hover:bg-pink-400 shadow-[0_0_15px_rgba(236,72,153,0.5)]"
                                        >
                                            PUBLISH TO WIKIDATA
                                        </button>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            )}

            <Footer />
        </div>
    );
}
