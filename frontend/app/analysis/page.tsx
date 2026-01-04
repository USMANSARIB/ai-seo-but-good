"use client";
import { useState, useEffect } from "react";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import OverlayView from "@/components/analysis/OverlayView";
import { Activity } from "lucide-react";

export default function AnalysisPage() {
    const [scans, setScans] = useState<any[]>([]);
    const [selectedResultId, setSelectedResultId] = useState<string | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetch("http://127.0.0.1:8000/scans/recent")
            .then(res => res.json())
            .then(data => {
                setScans(data.scans || []);
                // Auto-select first result of first scan if available
                if (data.scans && data.scans.length > 0 && data.scans[0].results && data.scans[0].results.length > 0) {
                     setSelectedResultId(data.scans[0].results[0].id);
                }
                setLoading(false);
            })
            .catch(e => {
                console.error("Failed to fetch scans", e);
                setLoading(false);
            });
    }, []);

    return (
        <div className="min-h-screen bg-background text-foreground font-mono">
            <Navbar />
            <div className="pt-24 pb-12 px-6 max-w-7xl mx-auto">
                <header className="mb-8 border-b border-border pb-6">
                    <h1 className="text-2xl font-bold text-text-primary flex items-center gap-2">
                        <Activity className="w-6 h-6" />
                        Causal Overlay Analysis
                    </h1>
                    <p className="text-sm text-text-secondary mt-2">
                        Explainable AI Diagnostics <span className="text-xs bg-text-primary text-background px-1 ml-1 rounded">BETA</span>
                    </p>
                    <p className="text-xs text-text-secondary mt-1">
                        Understanding why models rank competitors higher without altering core data.
                    </p>
                </header>

                <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
                    {/* Sidebar: Scans */}
                    <div className="lg:col-span-1 border-r border-border pr-6">
                         <h2 className="text-sm font-bold mb-4 text-text-primary uppercase tracking-wider">Recent Scans</h2>
                         {loading ? (
                             <div className="text-xs text-text-secondary animate-pulse">Loading scans...</div>
                         ) : scans.length === 0 ? (
                             <div className="text-xs text-text-secondary">No scans found. Run a scan from the Dashboard first.</div>
                         ) : (
                             <div className="space-y-4">
                                 {scans.map(scan => (
                                     <div key={scan.id} className="border-b border-border pb-4 last:border-0">
                                         <div className="flex justify-between items-center mb-2">
                                             <span className="font-bold text-xs">{new Date(scan.created_at).toLocaleDateString()}</span>
                                             <span className={`px-1.5 py-0.5 text-[10px] uppercase font-bold ${
                                                 scan.status === 'completed' ? 'bg-green-500/10 text-green-500' : 'bg-yellow-500/10 text-yellow-500'
                                             }`}>{scan.status}</span>
                                         </div>
                                         <div className="font-mono text-[10px] opacity-70 mb-2">ID: {scan.id.slice(0,8)}... ({scan.prompt_count} Prompts)</div>
                                         
                                         <div className="space-y-1 pl-2 border-l-2 border-border">
                                             {scan.results && scan.results.length > 0 ? (
                                                 scan.results.map((res: any) => (
                                                     <button
                                                         key={res.id}
                                                         onClick={() => setSelectedResultId(res.id)}
                                                         className={`block w-full text-left text-xs px-2 py-1 transition-colors ${
                                                             selectedResultId === res.id 
                                                             ? 'bg-text-primary text-background font-bold' 
                                                             : 'text-text-secondary hover:text-text-primary hover:bg-surface'
                                                         }`}
                                                     >
                                                         {res.model}
                                                     </button>
                                                 ))
                                             ) : (
                                                 <div className="text-[10px] text-text-secondary italic px-2">No results yet</div>
                                             )}
                                         </div>
                                     </div>
                                 ))}
                             </div>
                         )}
                    </div>

                    {/* Main: Overlay View */}
                    <div className="lg:col-span-3">
                        {selectedResultId ? (
                            <OverlayView resultId={selectedResultId} />
                        ) : (
                            <div className="h-64 flex flex-col items-center justify-center border border-dashed border-border text-text-secondary bg-surface/30">
                                <Activity className="w-10 h-10 mb-4 opacity-50" />
                                <p className="text-sm">Select a completed scan to analyze.</p>
                            </div>
                        )}
                    </div>
                </div>
            </div>
            <Footer />
        </div>
    );
}
