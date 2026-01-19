"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Search, Loader2 } from "lucide-react";

interface MagicSearchProps {
    onAnalyze: (url: string) => Promise<void>;
    isLoading: boolean;
}

export default function MagicSearch({ onAnalyze, isLoading }: MagicSearchProps) {
    const [url, setUrl] = useState("");

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!url.trim() || isLoading) return;
        await onAnalyze(url.trim());
    };

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="w-full max-w-2xl mx-auto"
        >
            <div className="text-center mb-8">
                <h1 className="text-3xl font-bold text-text-primary mb-2 font-mono tracking-tight">
                    SYSTEM INITIALIZATION
                </h1>
                <p className="text-text-secondary text-sm">
                    Enter your domain to begin AI perception analysis
                </p>
            </div>

            <form onSubmit={handleSubmit} className="relative">
                <div className="relative border border-border bg-surface hover:border-text-secondary transition-colors focus-within:border-text-primary">
                    <div className="absolute left-4 top-1/2 -translate-y-1/2 text-text-secondary">
                        <Search size={20} />
                    </div>
                    <input
                        type="text"
                        value={url}
                        onChange={(e) => setUrl(e.target.value)}
                        placeholder="yourbrand.com"
                        disabled={isLoading}
                        className="w-full bg-transparent pl-12 pr-32 py-4 text-text-primary placeholder:text-text-secondary focus:outline-none font-mono text-lg disabled:opacity-50"
                        autoFocus
                    />
                    <button
                        type="submit"
                        disabled={!url.trim() || isLoading}
                        className="absolute right-2 top-1/2 -translate-y-1/2 bg-text-primary text-background px-4 py-2 text-sm font-bold hover:bg-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                    >
                        {isLoading ? (
                            <>
                                <Loader2 size={16} className="animate-spin" />
                                ANALYZING
                            </>
                        ) : (
                            "ANALYZE →"
                        )}
                    </button>
                </div>
            </form>

            <div className="mt-4 text-center">
                <p className="text-xs text-text-secondary font-mono">
                    [ DEEP SCRAPE • COMPETITOR DETECTION • IDENTITY EXTRACTION ]
                </p>
            </div>
        </motion.div>
    );
}
