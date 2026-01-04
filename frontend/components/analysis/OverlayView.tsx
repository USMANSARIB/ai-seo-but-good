"use client";
import { useState, useEffect } from "react";
import { AlertCircle, FileText, Layout, Activity, CheckCircle } from "lucide-react";

interface OverlayViewProps {
    resultId: string;
}

export default function OverlayView({ resultId }: OverlayViewProps) {
    const [analyses, setAnalyses] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);

    const fetchAnalysis = () => {
        setLoading(true);
        fetch(`http://127.0.0.1:8000/analysis/results/${resultId}`)
            .then(res => res.json())
            .then(data => {
                setAnalyses(data.analyses || []);
                setLoading(false);
            })
            .catch(e => {
                console.error(e);
                setLoading(false);
            });
    };

    const runAnalysis = () => {
        setLoading(true);
        fetch(`http://127.0.0.1:8000/analysis/trigger/${resultId}`, { method: 'POST' })
            .then(res => res.json())
            .then(() => {
                fetchAnalysis();
            })
            .catch(e => {
                console.error(e);
                setLoading(false);
            });
    };

    useEffect(() => {
        fetchAnalysis();
    }, [resultId]);

    if (loading) return <div className="p-8 text-center animate-pulse font-mono text-text-secondary">Running Diagnostic Overlay...</div>;

    if (analyses.length === 0) {
        return (
            <div className="text-center p-12 border border-dashed border-border bg-surface/50">
                <Activity className="w-12 h-12 mx-auto text-text-secondary mb-4" />
                <h3 className="text-lg font-bold mb-2 text-text-primary">No Analysis Found</h3>
                <p className="text-sm text-text-secondary mb-6">Run the Causal Overlay to detect structural patterns and information gaps.</p>
                <button 
                    onClick={runAnalysis}
                    className="bg-text-primary text-background px-6 py-2 font-bold hover:bg-white transition-colors text-sm"
                >
                    Run Diagnostics
                </button>
            </div>
        );
    }

    // Group by engine
    const ig = analyses.filter(a => a.engine === "information_gain");
    const sb = analyses.filter(a => a.engine === "structural_bias");
    const ir = analyses.filter(a => a.engine === "ingestion_readiness");
    const na = analyses.filter(a => a.engine === "narrative_attribution");
    const sf = analyses.filter(a => a.engine === "suggested_fixes");

    return (
        <div className="space-y-8 animate-in fade-in duration-500 font-mono">
            {/* Disclaimer */}
            <div className="border border-yellow-500/20 bg-yellow-500/5 p-4 flex items-start gap-3">
                <AlertCircle className="w-5 h-5 text-yellow-500 flex-shrink-0 mt-0.5" />
                <div>
                    <h4 className="text-sm font-bold text-yellow-500 uppercase tracking-wide">Explanatory Only</h4>
                    <p className="text-xs text-text-secondary mt-1">
                        These insights identify observable patterns in structure and information density. 
                        They do not guarantee ranking improvements. Core metrics are immutable.
                    </p>
                </div>
            </div>

            {/* Engine 1: Information Gain */}
            <section className="border border-border bg-surface p-6">
                <div className="flex items-center gap-2 mb-6 border-b border-border pb-4">
                    <Activity className="w-5 h-5 text-text-primary" />
                    <h3 className="font-bold text-lg text-text-primary">Information Gain Detector</h3>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {ig.map((item, idx) => (
                        <div key={idx} className="bg-background border border-border p-4">
                            <h4 className="font-bold mb-2 text-sm text-text-primary">{item.target}</h4>
                            <div className="grid grid-cols-3 gap-2 text-center text-xs">
                                <div className="p-2 bg-surface">
                                    <div className="font-bold text-lg text-text-primary">{item.data.signals.numeric_facts}</div>
                                    <div className="text-text-secondary">Numeric</div>
                                </div>
                                <div className="p-2 bg-surface">
                                    <div className="font-bold text-lg text-text-primary">{item.data.signals.temporal_signals}</div>
                                    <div className="text-text-secondary">Temporal</div>
                                </div>
                                <div className="p-2 bg-surface">
                                    <div className={`font-bold text-lg ${item.data.signals.procedural_depth ? 'text-green-500' : 'text-text-secondary'}`}>
                                        {item.data.signals.procedural_depth ? 'YES' : 'NO'}
                                    </div>
                                    <div className="text-text-secondary">Procedural</div>
                                </div>
                            </div>
                        </div>
                    ))}
                    {ig.length === 0 && <div className="text-sm text-text-secondary italic">No data available for this engine.</div>}
                </div>
            </section>

            {/* Engine 2: Structural Bias */}
            <section className="border border-border bg-surface p-6">
                 <div className="flex items-center gap-2 mb-6 border-b border-border pb-4">
                    <Layout className="w-5 h-5 text-text-primary" />
                    <h3 className="font-bold text-lg text-text-primary">Structural Bias Analyzer</h3>
                </div>
                <div className="space-y-4">
                    {sb.map((item, idx) => (
                        <div key={idx} className="flex items-center justify-between bg-background p-4 border border-border">
                            <span className="font-bold text-sm text-text-primary">{item.target}</span>
                            <div className="flex gap-2">
                                {item.data.detected.map((d: string, i: number) => (
                                    <span key={i} className="px-2 py-1 bg-surface border border-border text-xs uppercase font-mono text-text-secondary">
                                        {d}
                                    </span>
                                ))}
                                {item.data.detected.length === 0 && <span className="text-text-secondary text-xs italic">No structural bias detected</span>}
                            </div>
                        </div>
                    ))}
                    {sb.length === 0 && <div className="text-sm text-text-secondary italic">No data available for this engine.</div>}
                </div>
            </section>

             {/* Engine 4: Ingestion Readiness */}
             <section className="border border-border bg-surface p-6">
                 <div className="flex items-center gap-2 mb-6 border-b border-border pb-4">
                    <FileText className="w-5 h-5 text-text-primary" />
                    <h3 className="font-bold text-lg text-text-primary">Ingestion Readiness</h3>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {ir.map((item, idx) => (
                        <div key={idx} className="bg-background border border-border p-4">
                            <div className="flex justify-between mb-2">
                                <h4 className="font-bold text-sm text-text-primary">{item.target}</h4>
                                <span className={`text-xs px-2 py-0.5 font-bold ${
                                    item.data.level === 'HIGH' ? 'bg-green-500/20 text-green-500' : 
                                    item.data.level === 'MEDIUM' ? 'bg-yellow-500/20 text-yellow-500' : 'bg-red-500/20 text-red-500'
                                }`}>{item.data.level}</span>
                            </div>
                            <ul className="text-xs text-text-secondary list-disc pl-4 space-y-1">
                                {item.data.reasons.length > 0 ? item.data.reasons.map((r: string, i: number) => (
                                    <li key={i}>{r}</li>
                                )) : <li>No issues detected.</li>}
                            </ul>
                        </div>
                    ))}
                    {ir.length === 0 && <div className="text-sm text-text-secondary italic">No data available for this engine.</div>}
                </div>
            </section>

            {/* Engine 5: Suggested Fixes */}
            <section className="border border-border bg-surface p-6">
                <div className="flex items-center gap-2 mb-6 border-b border-border pb-4">
                    <CheckCircle className="w-5 h-5 text-text-primary" />
                    <h3 className="font-bold text-lg text-text-primary">Suggested Fixes</h3>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                     {sf.map((item, idx) => (
                        <div key={idx} className="bg-background border border-border p-4">
                            <h4 className="font-bold mb-2 text-sm text-text-primary">{item.target}</h4>
                            {item.data.suggested_formats.length > 0 ? (
                                <ul className="text-xs text-text-secondary list-disc pl-4 space-y-1">
                                    {item.data.suggested_formats.map((fmt: string, i: number) => (
                                        <li key={i}>{fmt}</li>
                                    ))}
                                </ul>
                            ) : (
                                <p className="text-xs text-green-500">No structural gaps detected.</p>
                            )}
                            <p className="mt-3 text-[10px] text-text-secondary italic border-t border-border pt-2">
                                {item.data.disclaimer}
                            </p>
                        </div>
                     ))}
                     {sf.length === 0 && <div className="text-sm text-text-secondary italic">No suggestions available.</div>}
                </div>
            </section>
            
            <div className="text-center text-xs text-text-secondary pt-8 border-t border-border">
                Scan ID: {resultId} • Classification: {analyses[0]?.classification}
            </div>
        </div>
    );
}
