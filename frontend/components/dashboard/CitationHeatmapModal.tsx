import React from 'react';

interface CitationHeatmapModalProps {
    isOpen: boolean;
    onClose: () => void;
    prompt: string;
    model: string;
}

const DEMO_CITATION_DATA = [
    {
        id: "[1]",
        claim: "HubSpot is generally considered the best CRM for scaling startups due to its ease of use and powerful free tier.",
        source_url: "https://review-site.com/best-crm",
        source_text: "Best for scaling startups due to ease of use. The free tier is generous.",
        confidence: 0.92,
        element: "p"
    },
    {
        id: "[2]",
        claim: "However, Salesforce offers more customization for enterprise needs.",
        source_url: "https://tech-blog.com/salesforce-vs-hubspot",
        source_text: "Salesforce offers unparalleled customization for complex enterprise workflows.",
        confidence: 0.88,
        element: "blockquote"
    }
];

export default function CitationHeatmapModal({ isOpen, onClose, prompt, model }: CitationHeatmapModalProps) {
    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
            <div className="w-full max-w-4xl bg-background border border-border shadow-2xl flex flex-col max-h-[90vh]">
                {/* Header */}
                <div className="flex items-center justify-between p-6 border-b border-border bg-surface/50">
                    <div>
                        <h2 className="text-xl font-bold text-text-primary flex items-center gap-2">
                            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></span>
                            Causal Intelligence Heatmap (V8.2)
                        </h2>
                        <p className="text-sm text-text-secondary mt-1 font-mono">
                            Analyzing: {model.toUpperCase()} response for "{prompt}"
                        </p>
                    </div>
                    <button
                        onClick={onClose}
                        className="text-text-secondary hover:text-text-primary transition-colors text-2xl"
                    >
                        ×
                    </button>
                </div>

                {/* Content Grid */}
                <div className="flex-1 overflow-y-auto p-6 bg-grid-white/[0.02]">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                        {/* Left: AI Response */}
                        <div className="space-y-4">
                            <h3 className="text-sm font-bold text-text-secondary uppercase tracking-wider border-b border-border pb-2">
                                AI Generated Response
                            </h3>
                            <div className="font-mono text-sm leading-relaxed p-4 bg-surface border border-border">
                                <p>
                                    <span className="bg-green-500/20 text-green-300 border-b border-green-500/50 cursor-pointer transition-colors p-0.5 rounded">
                                        HubSpot is generally considered the best CRM for scaling startups due to its ease of use and powerful free tier [1].
                                    </span>
                                    {" "}
                                    <span className="bg-blue-500/20 text-blue-300 border-b border-blue-500/50 cursor-pointer transition-colors p-0.5 rounded">
                                        However, Salesforce offers more customization for enterprise needs [2].
                                    </span>
                                    {" "}
                                    Zoho CRM is a strong budget alternative with extensive automation features [3].
                                </p>
                            </div>
                        </div>

                        {/* Right: Source Attribution */}
                        <div className="space-y-4">
                            <h3 className="text-sm font-bold text-text-secondary uppercase tracking-wider border-b border-border pb-2">
                                Source Verification (Heatmap)
                            </h3>
                            <div className="space-y-4">
                                {DEMO_CITATION_DATA.map((cite, idx) => (
                                    <div key={idx} className="border border-border bg-background p-4 relative group hover:border-text-primary transition-colors">
                                        <div className="absolute top-2 right-2 text-xs font-mono text-text-secondary flex items-center gap-1">
                                            Citation {cite.id}
                                            <div className="w-16 h-1 bg-surface rounded overflow-hidden">
                                                <div
                                                    className="h-full bg-green-500"
                                                    style={{ width: `${cite.confidence * 100}%` }}
                                                />
                                            </div>
                                        </div>

                                        <div className="text-xs text-text-secondary mb-1 flex items-center gap-1">
                                            🔗 <span className="truncate max-w-[200px]">{cite.source_url}</span>
                                        </div>

                                        <p className="text-sm text-text-primary font-medium italic mb-2 border-l-2 border-green-500 pl-2">
                                            "{cite.source_text}"
                                        </p>

                                        <div className="flex gap-2 text-xs">
                                            <span className="bg-surface px-2 py-1 border border-border">
                                                Input: {cite.element}
                                            </span>
                                            <span className="text-green-500 px-2 py-1">
                                                Match Confidence: {(cite.confidence * 100).toFixed(0)}%
                                            </span>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                </div>

                {/* Footer Insight */}
                <div className="p-6 border-t border-border bg-surface/50">
                    <div className="flex items-start gap-3">
                        <div className="w-8 h-8 rounded-full bg-blue-500/10 flex items-center justify-center text-blue-500">
                            💡
                        </div>
                        <div>
                            <h4 className="font-bold text-text-primary text-sm">Actionable Insight</h4>
                            <p className="text-sm text-text-secondary">
                                Competitor is winning on "Free Tier" keywords. Their pricing page explicitly mentions "Generous Free Tier" in a bold paragraph.
                                <span className="text-text-primary font-bold cursor-pointer hover:underline ml-1">
                                    Click to optimize your Pricing Page →
                                </span>
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
